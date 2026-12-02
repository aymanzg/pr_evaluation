"""Whitelisted endpoints used by the /evaluation single-page app (and the desk Hub page)."""

import frappe
from frappe import _
from frappe.utils import cint, flt, getdate, nowdate

from pr_evaluation.utils import (
	PERFORMANCE_LEVELS,
	get_employee_for_user,
	get_profiles,
	manager_map,
	template_for_employee,
	get_reports,
	get_settings,
	can_view_all,
	is_hr,
	period_dates,
	CALENDAR_PERIODS,
)

LEVEL_ORDER = [lvl for _, lvl in PERFORMANCE_LEVELS]


def _resolve_evaluator(evaluator=None):
	me = get_employee_for_user()
	if evaluator and evaluator != me:
		if not can_view_all():
			frappe.throw(_("Only HR can view another manager's team."), frappe.PermissionError)
		return evaluator
	return me


def _period_presets():
	"""{year: {period: [from, to]}} for last year and this year."""
	year = getdate(nowdate()).year
	return {y: {p: [str(d) for d in period_dates(p, y)] for p in CALENDAR_PERIODS} for y in (year - 1, year)}


def _scope_filters(scope=None):
	"""'mine' narrows lists to what the current user evaluated; 'all' is limited by permissions anyway."""
	return {"evaluator_user": frappe.session.user} if scope == "mine" else {}


def _require_admin():
	if not is_hr():
		frappe.throw(_("Only evaluation administrators can do this."), frappe.PermissionError)


def _employee_card(name):
	return frappe.db.get_value(
		"Employee", name, ["name", "employee_name", "designation", "department", "image"], as_dict=True
	)


# ------------------------------------------------------------------ boot


@frappe.whitelist()
def boot():
	settings = get_settings()
	employee = get_employee_for_user()
	user = frappe.get_cached_doc("User", frappe.session.user)
	return {
		"user": frappe.session.user,
		"full_name": user.full_name,
		"user_image": user.user_image,
		"employee": employee,
		"employee_name": frappe.db.get_value("Employee", employee, "employee_name") if employee else None,
		"is_admin": is_hr(),
		"can_view_all": can_view_all(),
		"lang": frappe.local.lang or "ar",
		"has_team": bool(employee and get_reports(employee, False)),
		"settings": {
			"role_weight": flt(settings.role_weight),
			"behavioral_weight": flt(settings.behavioral_weight),
			"behavioral_template": settings.behavioral_template,
			"default_template": settings.default_template,
			"project_template": settings.get("project_template"),
			"low_score_threshold": cint(settings.low_score_threshold) or 2,
			"review_after_days": cint(settings.review_after_days) or 60,
			"allow_indirect_reports": cint(settings.allow_indirect_reports),
			"prevent_overlap": cint(settings.prevent_overlap),
		},
		"templates": frappe.get_all(
			"Evaluation Template",
			filters={"is_active": 1},
			fields=["name", "template_type"],
			order_by="name asc",
		),
		"levels": LEVEL_ORDER,
		"feedback_points": frappe.get_all(
			"Evaluation Feedback Point",
			filters={"is_active": 1},
			fields=["name", "label", "label_ar", "point_type", "icon", "color", "description", "description_ar"],
			order_by="sort_order asc, label asc",
		),
		"period_presets": _period_presets(),
	}


@frappe.whitelist()
def search_employees(txt="", only_managers=0):
	"""Employee picker for admins (e.g. choosing which manager's team to view)."""
	_require_admin()
	filters = {"status": "Active"}
	or_filters = None
	if txt:
		or_filters = {"employee_name": ["like", f"%{txt}%"], "name": ["like", f"%{txt}%"]}
	rows = frappe.get_all(
		"Employee",
		filters=filters,
		or_filters=or_filters,
		fields=["name", "employee_name", "designation", "image"],
		order_by="employee_name asc",
		limit=20,
	)
	if cint(only_managers):
		managers = {m for m in manager_map().values() if m}
		rows = [r for r in rows if r.name in managers]
	return rows


# ------------------------------------------------------------------ home


@frappe.whitelist()
def get_dashboard(evaluator=None):
	evaluator = _resolve_evaluator(evaluator)
	settings = get_settings()
	data = {
		"evaluator": evaluator,
		"evaluator_name": frappe.db.get_value("Employee", evaluator, "employee_name") if evaluator else None,
		"is_hr": is_hr(),
		"settings": {
			"role_weight": flt(settings.role_weight),
			"behavioral_weight": flt(settings.behavioral_weight),
			"behavioral_template": settings.behavioral_template,
		},
		"team": [],
		"cycles": [],
		"stats": {},
		"templates": frappe.get_all(
			"Evaluation Template", filters={"is_active": 1, "template_type": "Role"}, pluck="name", order_by="name asc"
		),
		"period_presets": _period_presets(),
	}
	if not evaluator:
		return data

	team_ids = get_reports(evaluator, cint(settings.allow_indirect_reports))
	direct = set(get_reports(evaluator, False))
	employees = frappe.get_all(
		"Employee",
		filters={"name": ["in", team_ids or [""]]},
		fields=["name", "employee_name", "designation", "department", "image", "reports_to"],
		order_by="employee_name asc",
	)
	evals = frappe.get_all(
		"Employee Evaluation",
		filters={"employee": ["in", team_ids or [""]], "docstatus": ["<", 2]},
		fields=[
			"name", "employee", "from_date", "to_date", "docstatus", "overall_score", "performance_level",
			"pending_count", "rated_count", "na_count", "evaluation_cycle", "evaluator",
		],
		order_by="to_date desc",
	)
	latest, history = {}, {}
	for ev in evals:
		history.setdefault(ev.employee, []).append(ev)
		latest.setdefault(ev.employee, ev)

	profiles = get_profiles()
	for e in employees:
		p = profiles.get(e.name)
		if p and p.job_title:
			e.designation = p.job_title
		e.department = (p and p.evaluation_department) or e.department
		submitted = [h for h in history.get(e.name, []) if h.docstatus == 1]
		trend = flt(submitted[0].overall_score - submitted[1].overall_score, 2) if len(submitted) >= 2 else None
		data["team"].append(
			{
				**e,
				"direct": e.name in direct,
				"template": (p and p.template) or template_for_employee(e.name, e.designation),
				"last": latest.get(e.name),
				"trend": trend,
				"history": [{"name": h.name, "to_date": h.to_date, "score": h.overall_score} for h in reversed(submitted[:6])],
			}
		)

	data["cycles"] = frappe.get_all(
		"Evaluation Cycle",
		filters={"evaluator": evaluator},
		fields=["name", "cycle_name", "from_date", "to_date", "status", "total_employees", "completed_count", "average_score"],
		order_by="creation desc",
		limit=12,
	)

	mine = [e for e in evals if e.evaluator == evaluator]
	year = getdate(nowdate()).year
	this_year = [e for e in mine if e.docstatus == 1 and getdate(e.to_date).year == year]
	levels = {}
	for e in this_year:
		levels[e.performance_level] = levels.get(e.performance_level, 0) + 1
	data["stats"] = {
		"team_size": len(employees),
		"drafts": len([e for e in mine if e.docstatus == 0]),
		"submitted_this_year": len(this_year),
		"average_score": flt(sum(e.overall_score for e in this_year) / len(this_year), 2) if this_year else 0,
		"levels": levels,
	}
	return data


@frappe.whitelist()
def start_cycle(cycle_name, from_date, to_date, employees, period="Custom", evaluator=None, period_year=None):
	"""Create an Evaluation Cycle for the selected team members and their draft evaluations."""
	evaluator = _resolve_evaluator(evaluator)
	if not evaluator:
		frappe.throw(_("Your user is not linked to an active Employee record."))
	employees = frappe.parse_json(employees) or []
	if not employees:
		frappe.throw(_("Select at least one employee."))

	cycle = frappe.get_doc(
		{
			"doctype": "Evaluation Cycle",
			"cycle_name": cycle_name,
			"evaluator": evaluator,
			"period": period,
			"period_year": cint(period_year) or None,
			"from_date": from_date,
			"to_date": to_date,
			"employees": [
				{"employee": e.get("employee"), "template": e.get("template"), "evaluation_basis": e.get("evaluation_basis") or "Role"}
				for e in employees
			],
		}
	)
	cycle.insert()
	result = cycle.create_evaluations()
	result["cycle"] = cycle.name
	result["first_evaluation"] = next((r.evaluation for r in cycle.employees if r.evaluation), None)
	return result


# ------------------------------------------------------------------ evaluation


def _rows(rows, fields):
	return [{f: r.get(f) for f in fields} for r in rows]


@frappe.whitelist()
def get_evaluation(name):
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("read")
	admin = is_hr()
	rating_fields = ["name", "criterion", "description", "weight", "rating", "evidence"]
	action_fields = ["name", "criterion", "rating", "evidence", "action", "owner_name", "deadline", "review_date", "status"]
	history = frappe.get_all(
		"Employee Evaluation",
		filters={"employee": doc.employee, "docstatus": 1, "name": ["!=", doc.name]},
		fields=["name", "from_date", "to_date", "overall_score", "performance_level", "evaluator_name"],
		order_by="to_date desc",
		limit=6,
	)
	if not admin:
		# managers only see history they are allowed to read
		history = [h for h in history if frappe.has_permission("Employee Evaluation", "read", h.name)]
	return {
		"name": doc.name,
		"docstatus": doc.docstatus,
		"employee": {**_employee_card(doc.employee), "designation": doc.job_title or doc.designation},
		"job_title": doc.job_title,
		"evaluation_department": doc.evaluation_department,
		"evaluator": doc.evaluator,
		"evaluator_name": doc.evaluator_name,
		"evaluation_cycle": doc.evaluation_cycle,
		"cycle_name": frappe.db.get_value("Evaluation Cycle", doc.evaluation_cycle, "cycle_name") if doc.evaluation_cycle else None,
		"from_date": doc.from_date,
		"to_date": doc.to_date,
		"evaluation_basis": doc.evaluation_basis or "Role",
		"project_tasks": _rows(doc.project_tasks, ["name", "project", "task", "description", "erp_project", "rating", "weight", "evidence", "due_date", "completed_on"]),
		"template": doc.template,
		"template_focus": frappe.db.get_value("Evaluation Template", doc.template, "focus") if doc.template else None,
		"behavioral_template": doc.behavioral_template,
		"role_criteria": _rows(doc.role_criteria, rating_fields),
		"behavioral_criteria": _rows(doc.behavioral_criteria, rating_fields),
		"action_plan": _rows(doc.action_plan, action_fields),
		"strength_points": [p.point for p in doc.strength_points],
		"improvement_points": [p.point for p in doc.improvement_points],
		"strengths": doc.strengths,
		"development_areas": doc.development_areas,
		"manager_comments": doc.manager_comments,
		"role_weight": doc.role_weight,
		"behavioral_weight": doc.behavioral_weight,
		"role_score": doc.role_score,
		"behavioral_score": doc.behavioral_score,
		"overall_score": doc.overall_score,
		"overall_percentage": doc.overall_percentage,
		"performance_level": doc.performance_level,
		"rated_count": doc.rated_count,
		"na_count": doc.na_count,
		"pending_count": doc.pending_count,
		"modified": doc.modified,
		"can_edit": doc.docstatus == 0 and frappe.has_permission("Employee Evaluation", "write", doc),
		"can_cancel": doc.docstatus == 1 and admin,
		"can_delete": doc.docstatus == 0 and frappe.has_permission("Employee Evaluation", "delete", doc),
		"history": history,
	}


def _apply_changes(doc, data):
	data = frappe.parse_json(data) or {}
	ratings = {r["name"]: r for r in data.get("ratings") or [] if r.get("name")}
	for row in list(doc.role_criteria) + list(doc.behavioral_criteria):
		if row.name in ratings:
			r = ratings[row.name]
			rating = (r.get("rating") or "").strip()
			if rating not in ("", "N/A", "1", "2", "3", "4", "5"):
				frappe.throw(_("Invalid rating {0}").format(rating))
			row.rating = rating or None
			row.evidence = r.get("evidence")
	if "project_tasks" in data:
		doc.set("project_tasks", [])
		for t in data.get("project_tasks") or []:
			if not (t.get("project") or "").strip() or not (t.get("task") or "").strip():
				continue
			rating = (t.get("rating") or "").strip()
			if rating not in ("", "N/A", "1", "2", "3", "4", "5"):
				frappe.throw(_("Invalid rating {0}").format(rating))
			doc.append(
				"project_tasks",
				{**{k: t.get(k) for k in ("project", "task", "description", "erp_project", "evidence", "due_date", "completed_on")},
					"rating": rating or None, "weight": t.get("weight") or 1},
			)
	for field, kind in (("strength_points", "Strength"), ("improvement_points", "Improvement")):
		if field in data:
			valid = set(frappe.get_all("Evaluation Feedback Point", filters={"point_type": kind}, pluck="name"))
			doc.set(field, [{"point": p} for p in dict.fromkeys(data.get(field) or []) if p in valid])
	for field in ("strengths", "development_areas", "manager_comments"):
		if field in data:
			doc.set(field, data.get(field))
	if "action_plan" in data:
		doc.set("action_plan", [])
		for a in data.get("action_plan") or []:
			if not (a.get("criterion") or "").strip():
				continue
			doc.append(
				"action_plan",
				{k: a.get(k) for k in ("criterion", "rating", "evidence", "action", "owner_name", "deadline", "review_date", "status")},
			)


@frappe.whitelist()
def save_evaluation(name, data):
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("write")
	if doc.docstatus != 0:
		frappe.throw(_("This evaluation is already submitted and cannot be changed."))
	_apply_changes(doc, data)
	doc.save()
	return get_evaluation(name)


@frappe.whitelist()
def submit_evaluation(name, data=None):
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("submit")
	if data:
		_apply_changes(doc, data)
		doc.save()
	doc.submit()
	return get_evaluation(name)


@frappe.whitelist()
def cancel_evaluation(name):
	_require_admin()
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.cancel()
	return get_evaluation(name)


@frappe.whitelist()
def delete_evaluation(name):
	doc = frappe.get_doc("Employee Evaluation", name)
	if doc.docstatus == 1:
		frappe.throw(_("Submitted evaluations cannot be deleted."))
	frappe.delete_doc("Employee Evaluation", name)
	return True


@frappe.whitelist()
def change_basis(name, basis, template=None):
	"""Switch a draft between role-based and project-based evaluation."""
	if basis not in ("Role", "Projects"):
		frappe.throw(_("Invalid evaluation basis."))
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("write")
	if doc.docstatus != 0:
		frappe.throw(_("This evaluation is already submitted and cannot be changed."))
	doc.evaluation_basis = basis
	if basis == "Role":
		doc.template = template or doc.template or template_for_employee(doc.employee, doc.designation)
	doc.load_criteria()
	doc.save()
	return get_evaluation(name)


def _project_criteria():
	template = get_settings().get("project_template")
	if not template or not frappe.db.exists("Evaluation Template", template):
		return []
	return [
		{"task": c.criterion, "description": c.description, "weight": flt(c.weight) or 1}
		for c in frappe.get_doc("Evaluation Template", template).criteria
	]


@frappe.whitelist()
def get_erp_projects(name):
	"""Projects the employee worked on in the evaluation period, from submitted Sales Invoices
	where one of the employee's Sales Persons is in the sales team (as in the previous system)."""
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("read")
	sales_persons = frappe.get_all("Sales Person", filters={"employee": doc.employee}, pluck="name")
	if not sales_persons:
		return {"sales_persons": [], "projects": []}
	rows = frappe.db.sql(
		"""
		select si.project, p.project_name, si.customer, si.customer_name,
			count(distinct si.name) as invoices,
			sum(si.base_net_total * ifnull(st.allocated_percentage, 0) / 100) as contribution,
			sum(si.base_net_total) as net_total,
			max(st.allocated_percentage) as share,
			min(si.posting_date) as first_invoice, max(si.posting_date) as last_invoice
		from `tabSales Invoice` si
		join `tabSales Team` st on st.parent = si.name and st.parenttype = 'Sales Invoice'
		left join `tabProject` p on p.name = si.project
		where si.docstatus = 1 and si.is_return = 0
			and si.posting_date between %(from_date)s and %(to_date)s
			and st.sales_person in %(sales_persons)s
			and ifnull(si.project, '') != ''
		group by si.project
		order by net_total desc
		""",
		{"from_date": doc.from_date, "to_date": doc.to_date, "sales_persons": tuple(sales_persons)},
		as_dict=True,
	)
	added = {t.erp_project for t in doc.project_tasks if t.erp_project}
	added_names = {(t.project or "").lower() for t in doc.project_tasks}
	for r in rows:
		r["label"] = r.project_name or r.project
		r["already_added"] = r.project in added or r["label"].lower() in added_names
	return {"sales_persons": sales_persons, "projects": rows}


@frappe.whitelist()
def add_projects(name, projects):
	"""Add projects to a project-based evaluation; each project gets the standard project criteria."""
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("write")
	if doc.docstatus != 0:
		frappe.throw(_("This evaluation is already submitted and cannot be changed."))
	criteria = _project_criteria() or [{"task": _("Overall performance on this project"), "description": None, "weight": 1}]
	existing = {(t.project or "").lower() for t in doc.project_tasks}
	added = 0
	for p in frappe.parse_json(projects) or []:
		label = (p.get("label") or p.get("project") or "").strip()[:140]
		erp = p.get("erp_project") if p.get("erp_project") and frappe.db.exists("Project", p.get("erp_project")) else None
		if not label or label.lower() in existing:
			continue
		existing.add(label.lower())
		for c in criteria:
			doc.append("project_tasks", {"project": label, "erp_project": erp, **c})
		added += 1
	if doc.evaluation_basis != "Projects":
		doc.evaluation_basis = "Projects"
		doc.load_criteria()
	doc.save()
	return {"added": added, "evaluation": get_evaluation(name)}


@frappe.whitelist()
def change_template(name, template):
	doc = frappe.get_doc("Employee Evaluation", name)
	doc.check_permission("write")
	if doc.docstatus != 0:
		frappe.throw(_("This evaluation is already submitted and cannot be changed."))
	doc.template = template
	doc.load_criteria()
	doc.save()
	return get_evaluation(name)


@frappe.whitelist()
def list_evaluations(status=None, search=None, cycle=None, level=None, start=0, page_length=50, scope=None):
	filters = _scope_filters(scope)
	if status == "draft":
		filters["docstatus"] = 0
	elif status == "submitted":
		filters["docstatus"] = 1
	elif status == "cancelled":
		filters["docstatus"] = 2
	else:
		filters["docstatus"] = ["<", 2]
	if cycle:
		filters["evaluation_cycle"] = cycle
	if level:
		filters["performance_level"] = level
	or_filters = None
	if search:
		or_filters = {"employee_name": ["like", f"%{search}%"], "name": ["like", f"%{search}%"], "job_title": ["like", f"%{search}%"]}
	rows = frappe.get_list(
		"Employee Evaluation",
		filters=filters,
		or_filters=or_filters,
		fields=[
			"name", "employee", "employee_name", "designation", "job_title", "department", "evaluation_department",
			"evaluator_name", "from_date", "to_date", "docstatus", "overall_score", "performance_level", "pending_count",
			"rated_count", "evaluation_cycle",
		],
		order_by="modified desc",
		start=cint(start),
		page_length=cint(page_length) or 50,
	)
	images = {}
	if rows:
		images = dict(frappe.get_all("Employee", filters={"name": ["in", [r.employee for r in rows]]}, fields=["name", "image"], as_list=True))
	for r in rows:
		r["image"] = images.get(r.employee)
		r["designation"] = r.job_title or r.designation
		r["department"] = r.evaluation_department or r.department
	return rows


# ------------------------------------------------------------------ cycles


@frappe.whitelist()
def list_cycles(evaluator=None, scope=None):
	filters = _scope_filters(scope)
	if evaluator:
		filters["evaluator"] = _resolve_evaluator(evaluator)
	return frappe.get_list(
		"Evaluation Cycle",
		filters=filters,
		fields=[
			"name", "cycle_name", "evaluator", "evaluator_name", "from_date", "to_date", "status", "total_employees",
			"completed_count", "average_score", "creation",
		],
		order_by="creation desc",
		limit_page_length=200,
	)


@frappe.whitelist()
def get_cycle(name):
	doc = frappe.get_doc("Evaluation Cycle", name)
	doc.check_permission("read")
	doc.refresh_progress()
	rows = []
	for r in doc.employees:
		emp = _employee_card(r.employee) or {}
		ev = None
		if r.evaluation:
			ev = frappe.db.get_value(
				"Employee Evaluation", r.evaluation,
				["docstatus", "overall_score", "performance_level", "rated_count", "pending_count", "na_count"], as_dict=True,
			)
		rows.append(
			{
				"row": r.name,
				"employee": r.employee,
				"employee_name": r.employee_name,
				"designation": r.designation,
				"image": emp.get("image"),
				"template": r.template,
				"evaluation_basis": r.evaluation_basis or "Role",
				"evaluation": r.evaluation,
				"status": r.evaluation_status,
				"ev": ev,
			}
		)
	return {
		"name": doc.name,
		"cycle_name": doc.cycle_name,
		"evaluator": doc.evaluator,
		"evaluator_name": doc.evaluator_name,
		"from_date": doc.from_date,
		"to_date": doc.to_date,
		"period": doc.period,
		"status": doc.status,
		"total_employees": doc.total_employees,
		"completed_count": doc.completed_count,
		"average_score": doc.average_score,
		"employees": rows,
		"can_edit": frappe.has_permission("Evaluation Cycle", "write", doc),
	}


@frappe.whitelist()
def add_cycle_employees(name, employees):
	doc = frappe.get_doc("Evaluation Cycle", name)
	doc.check_permission("write")
	existing = {r.employee for r in doc.employees}
	for e in frappe.parse_json(employees) or []:
		if e.get("employee") and e["employee"] not in existing:
			doc.append("employees", {"employee": e["employee"], "template": e.get("template"), "evaluation_basis": e.get("evaluation_basis") or "Role"})
	doc.save()
	doc.create_evaluations()
	return get_cycle(name)


@frappe.whitelist()
def remove_cycle_employee(name, row):
	doc = frappe.get_doc("Evaluation Cycle", name)
	doc.check_permission("write")
	target = next((r for r in doc.employees if r.name == row), None)
	if not target:
		return get_cycle(name)
	if target.evaluation and frappe.db.exists("Employee Evaluation", target.evaluation):
		if frappe.db.get_value("Employee Evaluation", target.evaluation, "docstatus") == 1:
			frappe.throw(_("This employee's evaluation is submitted and cannot be removed from the cycle."))
		frappe.delete_doc("Employee Evaluation", target.evaluation)
	doc.remove(target)
	doc.save()
	return get_cycle(name)


@frappe.whitelist()
def update_cycle(name, cycle_name=None, from_date=None, to_date=None):
	doc = frappe.get_doc("Evaluation Cycle", name)
	doc.check_permission("write")
	if cycle_name:
		doc.cycle_name = cycle_name
	if from_date and to_date:
		if frappe.db.exists("Employee Evaluation", {"evaluation_cycle": name, "docstatus": 1}):
			frappe.throw(_("Dates cannot change after evaluations in this cycle have been submitted."))
		doc.from_date, doc.to_date, doc.period = from_date, to_date, "Custom"
		for r in doc.employees:
			if r.evaluation:
				ev = frappe.get_doc("Employee Evaluation", r.evaluation)
				ev.from_date, ev.to_date = from_date, to_date
				ev.save()
	doc.save()
	return get_cycle(name)


@frappe.whitelist()
def delete_cycle(name):
	doc = frappe.get_doc("Evaluation Cycle", name)
	doc.check_permission("delete")
	frappe.delete_doc("Evaluation Cycle", name)
	return True


@frappe.whitelist()
def get_cycle_evaluations(cycle):
	doc = frappe.get_doc("Evaluation Cycle", cycle)
	doc.check_permission("read")
	return [
		{"employee": r.employee, "employee_name": r.employee_name, "evaluation": r.evaluation, "status": r.evaluation_status, "score": r.overall_score}
		for r in doc.employees
	]


# ------------------------------------------------------------------ analysis


@frappe.whitelist()
def get_analysis(from_date=None, to_date=None, department=None, evaluator=None, cycle=None, scope=None):
	filters = {"docstatus": 1, **_scope_filters(scope)}
	if from_date:
		filters["to_date"] = [">=", from_date]
	if to_date:
		filters["from_date"] = ["<=", to_date]
	if department:
		filters["evaluation_department"] = department
	if evaluator:
		filters["evaluator"] = evaluator
	if cycle:
		filters["evaluation_cycle"] = cycle
	evals = frappe.get_list(
		"Employee Evaluation",
		filters=filters,
		fields=[
			"name", "employee", "employee_name", "designation", "job_title", "department", "evaluation_department", "evaluator_name", "template",
			"overall_score", "role_score", "behavioral_score", "performance_level", "to_date",
		],
		order_by="overall_score desc",
		limit_page_length=0,
	)
	levels = {lvl: 0 for lvl in LEVEL_ORDER}
	depts = {}
	for e in evals:
		e.designation = e.job_title or e.designation
		e.department = e.evaluation_department or e.department
		if e.performance_level in levels:
			levels[e.performance_level] += 1
		d = depts.setdefault(e.department or _("No Department"), [])
		d.append(flt(e.overall_score))

	criteria = []
	if evals:
		rows = frappe.get_all(
			"Employee Evaluation Rating",
			filters={"parent": ["in", [e.name for e in evals]], "parenttype": "Employee Evaluation"},
			fields=["parentfield", "criterion", "rating"],
			limit_page_length=0,
		)
		agg = {}
		for r in rows:
			a = agg.setdefault((r.parentfield, r.criterion), {"section": "behavioral" if r.parentfield == "behavioral_criteria" else "role",
				"criterion": r.criterion, "count": 0, "sum": 0, "low": 0, "high": 0, "na": 0})
			if r.rating == "N/A":
				a["na"] += 1
			elif (r.rating or "").isdigit():
				v = int(r.rating)
				a["count"] += 1
				a["sum"] += v
				a["low"] += v <= 2
				a["high"] += v >= 4
		for a in agg.values():
			a["average"] = flt(a.pop("sum") / a["count"], 2) if a["count"] else 0
			criteria.append(a)
		criteria.sort(key=lambda x: x["average"])

	scores = [flt(e.overall_score) for e in evals]
	return {
		"count": len(evals),
		"average": flt(sum(scores) / len(scores), 2) if scores else 0,
		"levels": levels,
		"departments": sorted(
			[{"department": k, "count": len(v), "average": flt(sum(v) / len(v), 2)} for k, v in depts.items()],
			key=lambda x: -x["average"],
		),
		"evaluations": evals,
		"criteria": criteria,
	}


# ------------------------------------------------------------------ admin: templates & settings


@frappe.whitelist()
def list_templates():
	rows = frappe.get_all(
		"Evaluation Template",
		fields=["name", "template_type", "is_active", "focus", "total_weight", "modified"],
		order_by="template_type desc, name asc",
	)
	counts = {
		r.parent: r.n
		for r in frappe.db.sql(
			"select parent, count(*) n from `tabEvaluation Template Criterion` where parenttype='Evaluation Template' group by parent",
			as_dict=True,
		)
	}
	desigs = {}
	for d in frappe.get_all("Evaluation Template Designation", filters={"parenttype": "Evaluation Template"}, fields=["parent", "designation"]):
		desigs.setdefault(d.parent, []).append(d.designation)
	for r in rows:
		r["criteria_count"] = counts.get(r.name, 0)
		r["designations"] = desigs.get(r.name, [])
	return {"templates": rows, "designations": frappe.get_all("Designation", pluck="name", order_by="name asc")}


@frappe.whitelist()
def get_template(name):
	doc = frappe.get_doc("Evaluation Template", name)
	return {
		"name": doc.name,
		"template_name": doc.template_name,
		"template_type": doc.template_type,
		"is_active": doc.is_active,
		"focus": doc.focus,
		"designations": [d.designation for d in doc.designations],
		"criteria": [{"criterion": c.criterion, "description": c.description, "weight": c.weight} for c in doc.criteria],
	}


@frappe.whitelist()
def save_template(data):
	_require_admin()
	data = frappe.parse_json(data)
	name = data.get("name")
	if name and frappe.db.exists("Evaluation Template", name):
		doc = frappe.get_doc("Evaluation Template", name)
	else:
		doc = frappe.new_doc("Evaluation Template")
		doc.template_name = (data.get("template_name") or "").strip()
	doc.template_type = data.get("template_type") or "Role"
	doc.is_active = cint(data.get("is_active"))
	doc.focus = data.get("focus")
	doc.set("designations", [{"designation": d} for d in data.get("designations") or []])
	doc.set(
		"criteria",
		[
			{"criterion": (c.get("criterion") or "").strip(), "description": c.get("description"), "weight": flt(c.get("weight")) or 1}
			for c in data.get("criteria") or []
			if (c.get("criterion") or "").strip()
		],
	)
	doc.save()
	return get_template(doc.name)


@frappe.whitelist()
def save_settings(data):
	_require_admin()
	data = frappe.parse_json(data)
	s = frappe.get_doc("Evaluation Settings")
	for f in (
		"role_weight", "behavioral_weight", "behavioral_template", "default_template", "project_template", "low_score_threshold",
		"review_after_days", "allow_indirect_reports", "prevent_overlap",
	):
		if f in data:
			s.set(f, data[f])
	s.save()
	return boot()["settings"]
