"""Shared helpers: scoring, team hierarchy, template matching and permissions."""

import datetime

import frappe
from frappe import _
from frappe.utils import add_days, add_months, cint, flt, get_last_day, getdate, today

HR_ROLES = {"System Manager", "Evaluation Admin"}
# Can read every evaluation and cycle (read-only) but only edit their own team's.
VIEWER_ROLE = "Evaluation Viewer"
VIEWER_ROLES = {VIEWER_ROLE, "HR Manager"}
READ_PTYPES = {"read", "print", "email", "report", "export", "select"}

PERFORMANCE_LEVELS = [
	# (minimum score, level) — evaluated top-down on the 1–5 scale
	(4.5, "Outstanding"),
	(3.5, "Strong"),
	(2.5, "Meets Expectations"),
	(1.5, "Needs Improvement"),
	(0.01, "Unsatisfactory"),
]

# Calendar periods: (first month, last month) of the year
CALENDAR_PERIODS = {
	"Q1": (1, 3), "Q2": (4, 6), "Q3": (7, 9), "Q4": (10, 12),
	"H1": (1, 6), "H2": (7, 12), "Full Year": (1, 12),
}
# Older rolling presets, kept so existing cycles stay valid
PERIOD_MONTHS = {"Last 3 Months": 3, "Last 6 Months": 6, "Last 12 Months": 12}


def get_settings():
	return frappe.get_cached_doc("Evaluation Settings")


def is_hr(user=None):
	return bool(HR_ROLES.intersection(frappe.get_roles(user or frappe.session.user)))


def can_view_all(user=None):
	user = user or frappe.session.user
	return user == "Administrator" or is_hr(user) or bool(VIEWER_ROLES.intersection(frappe.get_roles(user)))


def can_open_app(user=None):
	"""Managers with at least one report, evaluation admins and viewers."""
	if can_view_all(user):
		return True
	employee = get_employee_for_user(user)
	return bool(employee and get_reports(employee, False))


def get_employee_for_user(user=None):
	user = user or frappe.session.user
	return frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, "name")


def period_dates(period, year=None, reference=None):
	"""Return (from_date, to_date) for a calendar period (Q1–Q4, H1/H2, Full Year) of `year`,
	or for an older rolling preset ending today."""
	if period in CALENDAR_PERIODS:
		year = cint(year) or getdate(reference or today()).year
		first, last = CALENDAR_PERIODS[period]
		return datetime.date(year, first, 1), get_last_day(datetime.date(year, last, 1))
	months = PERIOD_MONTHS.get(period)
	if not months:
		return None, None
	to_date = getdate(reference or today())
	from_date = add_days(add_months(to_date, -months), 1)
	return from_date, to_date


# ------------------------------------------------------------------ hierarchy


def get_profiles():
	"""Evaluation profiles keyed by employee (evaluation-only org data, independent from HR records)."""
	return {
		p.employee: p
		for p in frappe.get_all(
			"Evaluation Profile",
			fields=["employee", "job_title", "template", "evaluation_department", "evaluation_manager", "include_in_evaluation"],
		)
	}


def get_profile(employee):
	if not employee:
		return None
	return frappe.db.get_value(
		"Evaluation Profile",
		{"employee": employee},
		["employee", "job_title", "template", "evaluation_department", "evaluation_manager", "include_in_evaluation"],
		as_dict=True,
	)


def manager_map():
	"""employee -> evaluation manager. The Evaluation Profile wins; otherwise ERPNext's Reports To.
	Employees excluded from evaluations (or inactive) are left out."""
	profiles = get_profiles()
	result = {}
	for e in frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "reports_to"]):
		p = profiles.get(e.name)
		if p and not p.include_in_evaluation:
			continue
		result[e.name] = p.evaluation_manager if p else e.reports_to
	return result


def get_reports(manager, include_indirect=True):
	"""Employees who report to `manager` for evaluation (directly, or anywhere below when include_indirect)."""
	children = {}
	for emp, mgr in manager_map().items():
		if mgr:
			children.setdefault(mgr, []).append(emp)
	result, frontier, seen = [], [manager], {manager}
	while frontier:
		nxt = []
		for m in frontier:
			for emp in children.get(m, []):
				if emp in seen:
					continue
				seen.add(emp)
				result.append(emp)
				nxt.append(emp)
		frontier = nxt if include_indirect else []
	return result


def employee_role(employee):
	"""(job title, evaluation department) for display — profile first, ERPNext as fallback."""
	p = get_profile(employee)
	e = frappe.db.get_value("Employee", employee, ["designation", "department"], as_dict=True) or {}
	return (
		(p and p.job_title) or e.get("designation"),
		(p and p.evaluation_department) or None,
	)


def can_evaluate(manager, employee):
	if not manager or not employee or manager == employee:
		return False
	include_indirect = cint(get_settings().allow_indirect_reports)
	return employee in get_reports(manager, include_indirect)


# ------------------------------------------------------------------ templates


def find_template(designation):
	"""Role template linked to the designation, else the fallback template."""
	if designation:
		rows = frappe.get_all(
			"Evaluation Template Designation",
			filters={"designation": designation, "parenttype": "Evaluation Template"},
			pluck="parent",
		)
		for name in rows:
			if frappe.db.get_value("Evaluation Template", name, ["is_active", "template_type"]) == (1, "Role"):
				return name
	return get_settings().default_template


def template_for_employee(employee, designation=None):
	"""Role template from the Evaluation Profile, else from the ERPNext designation mapping."""
	p = get_profile(employee)
	if p and p.template:
		return p.template
	if designation is None:
		designation = frappe.db.get_value("Employee", employee, "designation")
	return find_template(designation)


# ------------------------------------------------------------------ scoring


def rating_value(row):
	r = (row.get("rating") or "").strip()
	return cint(r) if r.isdigit() else None


def section_score(rows):
	"""Weighted average (1–5) of rated rows; N/A and unrated rows are excluded."""
	total_w, total = 0.0, 0.0
	for row in rows or []:
		val = rating_value(row)
		if val is None:
			continue
		w = flt(row.get("weight")) or 1.0
		total_w += w
		total += val * w
	return (total / total_w) if total_w else 0.0


def combine(role_score, behavioral_score, role_weight, behavioral_weight):
	"""Combine the two sections. A section without any rating drops out and the other takes 100%."""
	parts = []
	if role_score:
		parts.append((role_score, flt(role_weight)))
	if behavioral_score:
		parts.append((behavioral_score, flt(behavioral_weight)))
	weight_sum = sum(w for _, w in parts)
	if not parts or not weight_sum:
		return 0.0
	return sum(s * w for s, w in parts) / weight_sum


def performance_level(score):
	for minimum, level in PERFORMANCE_LEVELS:
		if flt(score) >= minimum:
			return level
	return ""


# ------------------------------------------------------------------ permissions


def evaluation_query_conditions(user=None):
	user = user or frappe.session.user
	if can_view_all(user):
		return ""
	return f"`tabEmployee Evaluation`.`evaluator_user` = {frappe.db.escape(user)}"


def evaluation_has_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	if user == "Administrator" or is_hr(user):
		return True
	if (ptype or "read") in READ_PTYPES and can_view_all(user):
		return True
	if doc.get("__islocal") or not doc.get("evaluator_user"):
		# new document: ownership is enforced in validate()
		return True
	return doc.evaluator_user == user


def cycle_query_conditions(user=None):
	user = user or frappe.session.user
	if can_view_all(user):
		return ""
	return f"`tabEvaluation Cycle`.`evaluator_user` = {frappe.db.escape(user)}"


def cycle_has_permission(doc, ptype=None, user=None):
	return evaluation_has_permission(doc, ptype, user)


def ensure_evaluator(doc):
	"""Managers may only work on their own team; HR can act for anyone."""
	if not doc.evaluator:
		doc.evaluator = get_employee_for_user()
	if not doc.evaluator:
		frappe.throw(_("Your user is not linked to an active Employee record, so you cannot act as an evaluator."))
	if is_hr() or frappe.session.user == "Administrator":
		return
	if doc.evaluator != get_employee_for_user():
		frappe.throw(_("You can only create evaluations as yourself."))
