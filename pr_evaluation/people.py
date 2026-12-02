"""Evaluation-only org data: job titles, role templates, departments and evaluation managers.

This lives in Evaluation Profile / Evaluation Department and never changes the HR Employee record.
"""

import base64
import difflib
import io
import re

import frappe
from frappe import _
from frappe.utils import cint

from pr_evaluation.utils import find_template, get_profiles, is_hr

PROFILE_FIELDS = ("job_title", "template", "evaluation_department", "evaluation_manager", "include_in_evaluation")

# Job titles used by the company -> role template names (from the criteria document)
TITLE_ALIASES = {
	"influncers marketing manager": "Influencers' Marketing Manager",
	"influencers marketing manager": "Influencers' Marketing Manager",
	"influencers marketing coordinator": "Influencer Marketing Coordinator",
	"creative social media manager": "Creative & Social Media Manager - Digital Manager",
	"social media specialist": "Social Media Content Executive - Specialist",
	"social media content executive": "Social Media Content Executive - Specialist",
	"digital marketing executive": "Digital Marketing Specialist",
	"senior accounts director": "Senior PR Accounts Director",
	"senior media relations manager": "Media Relations Manager",
	"government relations representative": "Government Relations Admin",
	"account manager": "PR Account Manager",
	"media relations senior specialist": "Senior Media Relations Specialist",
}


def _require_admin():
	if not is_hr():
		frappe.throw(_("Only evaluation administrators can do this."), frappe.PermissionError)


def _norm(text):
	return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def _sim(a, b):
	a, b = _norm(a), _norm(b)
	if not a or not b:
		return 0
	ta, tb = set(a.split()), set(b.split())
	token = len(ta & tb) / max(len(ta), len(tb))
	return max(difflib.SequenceMatcher(None, a, b).ratio(), token)


# ------------------------------------------------------------------ read / save


@frappe.whitelist()
def get_people():
	_require_admin()
	profiles = get_profiles()
	employees = frappe.get_all(
		"Employee",
		filters={"status": "Active"},
		fields=["name", "employee_name", "designation", "department", "reports_to", "image", "user_id"],
		order_by="employee_name asc",
	)
	names = {e.name: e.employee_name for e in employees}
	rows = []
	for e in employees:
		p = profiles.get(e.name)
		rows.append(
			{
				"employee": e.name,
				"employee_name": e.employee_name,
				"image": e.image,
				"erp_designation": e.designation,
				"erp_template": find_template(e.designation),
				"erp_department": e.department,
				"erp_manager": e.reports_to,
				"erp_manager_name": names.get(e.reports_to) or (frappe.db.get_value("Employee", e.reports_to, "employee_name") if e.reports_to else None),
				"has_profile": bool(p),
				"job_title": p.job_title if p else None,
				"template": p.template if p else None,
				"evaluation_department": p.evaluation_department if p else None,
				"evaluation_manager": p.evaluation_manager if p else None,
				"include_in_evaluation": cint(p.include_in_evaluation) if p else 1,
			}
		)
	return {
		"rows": rows,
		"departments": frappe.get_all(
			"Evaluation Department", fields=["name", "department_name_ar", "head", "is_active"], order_by="name asc"
		),
		"templates": frappe.get_all(
			"Evaluation Template", filters={"template_type": "Role", "is_active": 1}, pluck="name", order_by="name asc"
		),
	}


def _check_loops(changes):
	"""Refuse manager assignments that would create a reporting loop."""
	profiles = get_profiles()
	managers = {
		e.name: (profiles[e.name].evaluation_manager if e.name in profiles else e.reports_to)
		for e in frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "reports_to"])
	}
	for c in changes:
		managers[c["employee"]] = c.get("evaluation_manager")
	for start in managers:
		seen, cur = set(), start
		while cur:
			if cur in seen:
				frappe.throw(
					_("Reporting loop detected around {0}. An employee cannot (indirectly) manage their own manager.").format(
						frappe.bold(frappe.db.get_value("Employee", start, "employee_name"))
					)
				)
			seen.add(cur)
			cur = managers.get(cur)


@frappe.whitelist()
def save_people(rows):
	_require_admin()
	rows = frappe.parse_json(rows) or []
	for r in rows:
		if r.get("evaluation_manager") and r["evaluation_manager"] == r["employee"]:
			frappe.throw(_("{0} cannot be their own manager.").format(r.get("employee_name") or r["employee"]))
	_check_loops(rows)
	for r in rows:
		emp = r["employee"]
		values = {f: r.get(f) for f in PROFILE_FIELDS}
		values["include_in_evaluation"] = cint(values["include_in_evaluation"])
		if frappe.db.exists("Evaluation Profile", emp):
			doc = frappe.get_doc("Evaluation Profile", emp)
			doc.update(values)
			doc.save()
		else:
			frappe.get_doc({"doctype": "Evaluation Profile", "employee": emp, **values}).insert()
	return get_people()


@frappe.whitelist()
def add_department(department_name, department_name_ar=None):
	_require_admin()
	department_name = (department_name or "").strip()
	if not department_name:
		frappe.throw(_("Department name is required."))
	if not frappe.db.exists("Evaluation Department", department_name):
		frappe.get_doc(
			{"doctype": "Evaluation Department", "department_name": department_name, "department_name_ar": department_name_ar}
		).insert()
	return get_people()["departments"]


# ------------------------------------------------------------------ Excel import


def _read_sheet(content):
	import openpyxl

	wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
	ws = wb.worksheets[0]
	rows = [[("" if c is None else str(c).strip()) for c in r] for r in ws.iter_rows(values_only=True)]
	header_idx, cols = None, {}
	for i, r in enumerate(rows[:20]):
		low = [_norm(c) for c in r]
		if any("name" in c for c in low) and any(k in " ".join(low) for k in ("role", "title", "position", "designation")):
			header_idx = i
			for j, c in enumerate(low):
				if "number" in c or c in ("id", "employee id", "emp no", "employee no"):
					cols.setdefault("number", j)
				elif "manager" in c:
					cols.setdefault("manager", j)
				elif "name" in c:
					cols.setdefault("name", j)
				elif any(k in c for k in ("role", "title", "position", "designation")):
					cols.setdefault("title", j)
				elif "department" in c or "section" in c:
					cols.setdefault("department", j)
			break
	if header_idx is None or "name" not in cols:
		frappe.throw(_("Could not find the header row. Expected columns like Employee Name, Job Role, Department, Direct Manager."))
	out = []
	for r in rows[header_idx + 1 :]:
		get = lambda k: r[cols[k]] if k in cols and cols[k] < len(r) else ""  # noqa: E731
		if not get("name"):
			continue
		out.append({k: get(k) for k in ("number", "name", "title", "department", "manager")})
	return out


def _match_template(title, templates):
	n = _norm(title)
	if not n:
		return None, 0
	for t in templates:
		if _norm(t) == n:
			return t, 1
	if n in TITLE_ALIASES and TITLE_ALIASES[n] in templates:
		return TITLE_ALIASES[n], 0.95
	best = max(templates, key=lambda t: _sim(t, title), default=None)
	score = _sim(best, title) if best else 0
	return (best, score) if score >= 0.75 else (None, score)


@frappe.whitelist()
def import_preview(content, filename=None):
	"""Parse an Excel employee list and propose matches. Nothing is saved here."""
	_require_admin()
	if "," in content[:100]:
		content = content.split(",", 1)[1]
	data = _read_sheet(base64.b64decode(content))

	employees = frappe.get_all("Employee", fields=["name", "employee_name", "status"])
	by_id = {e.name: e for e in employees}
	templates = frappe.get_all("Evaluation Template", filters={"template_type": "Role", "is_active": 1}, pluck="name")
	departments = set(frappe.get_all("Evaluation Department", pluck="name"))

	def find_employee(number, name):
		digits = re.sub(r"\D", "", number or "")
		if digits:
			cand = by_id.get(f"HR-EMP-{int(digits):05d}")
			if cand and _sim(cand.employee_name, name) >= 0.45:
				return cand, "number"
		best = max(employees, key=lambda e: _sim(e.employee_name, name), default=None)
		if best and _sim(best.employee_name, name) >= 0.6:
			return best, "name"
		return None, None

	# first pass: employees
	rows = []
	file_name_to_emp = {}
	for d in data:
		emp, how = find_employee(d["number"], d["name"])
		rows.append({"file": d, "employee": emp.name if emp else None, "employee_name": emp.employee_name if emp else None,
			"status": emp.status if emp else None, "matched_by": how})
		if emp:
			file_name_to_emp[_norm(d["name"])] = emp

	# second pass: template, department, manager
	for r in rows:
		d = r["file"]
		tpl, score = _match_template(d["title"], templates)
		r["job_title"] = d["title"]
		r["template"] = tpl
		r["template_confidence"] = round(score, 2)
		r["evaluation_department"] = d["department"] or None
		r["new_department"] = bool(d["department"]) and d["department"] not in departments
		mgr = None
		if d["manager"]:
			mgr = file_name_to_emp.get(_norm(d["manager"]))
			if not mgr:
				best = max(employees, key=lambda e: _sim(e.employee_name, d["manager"]), default=None)
				mgr = best if best and _sim(best.employee_name, d["manager"]) >= 0.6 else None
		r["evaluation_manager"] = mgr.name if mgr else None
		r["manager_name"] = mgr.employee_name if mgr else None
		warnings = []
		if not r["employee"]:
			warnings.append("employee_not_found")
		elif r["status"] != "Active":
			warnings.append("employee_not_active")
		if d["title"] and not tpl:
			warnings.append("no_template")
		if d["manager"] and not mgr:
			warnings.append("manager_not_found")
		elif mgr and mgr.status != "Active":
			warnings.append("manager_not_active")
		r["warnings"] = warnings
	return {"rows": rows, "templates": templates}


@frappe.whitelist()
def import_apply(rows):
	"""Create missing departments and upsert evaluation profiles for the confirmed rows."""
	_require_admin()
	rows = [r for r in (frappe.parse_json(rows) or []) if r.get("employee") and r.get("apply", True)]
	for dept in {r.get("evaluation_department") for r in rows if r.get("evaluation_department")}:
		if not frappe.db.exists("Evaluation Department", dept):
			frappe.get_doc({"doctype": "Evaluation Department", "department_name": dept}).insert()
	save_people(
		[
			{
				"employee": r["employee"],
				"employee_name": r.get("employee_name"),
				"job_title": r.get("job_title"),
				"template": r.get("template"),
				"evaluation_department": r.get("evaluation_department"),
				"evaluation_manager": r.get("evaluation_manager"),
				"include_in_evaluation": r.get("include_in_evaluation", 1),
			}
			for r in rows
		]
	)
	return {"imported": len(rows)}
