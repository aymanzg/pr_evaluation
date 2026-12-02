# Copyright (c) 2026, PR Arabia and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

LEVELS = ["Outstanding", "Strong", "Meets Expectations", "Needs Improvement", "Unsatisfactory"]
COLORS = ["#0f9d58", "#34a853", "#f4b400", "#f57c00", "#d93025"]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	evaluations = get_evaluations(filters)
	if filters.view == "By Criterion":
		return criterion_view(evaluations)
	return employee_view(evaluations)


def get_evaluations(filters):
	conditions = {"docstatus": 1 if filters.get("status", "Submitted") == "Submitted" else ["<", 2]}
	if filters.from_date:
		conditions["to_date"] = [">=", filters.from_date]
	if filters.to_date:
		conditions["from_date"] = ["<=", filters.to_date]
	for key in ("department", "evaluator", "template", "evaluation_cycle", "employee", "performance_level"):
		if filters.get(key):
			conditions[key] = filters.get(key)
	# frappe.get_list applies the app's permission rules (managers only see their own evaluations)
	return frappe.get_list(
		"Employee Evaluation",
		filters=conditions,
		fields=[
			"name", "employee", "employee_name", "designation", "department", "evaluator_name", "from_date", "to_date",
			"template", "role_score", "behavioral_score", "overall_score", "overall_percentage", "performance_level",
			"docstatus",
		],
		order_by="overall_score desc",
	)


def employee_view(evaluations):
	columns = [
		{"fieldname": "name", "label": _("Evaluation"), "fieldtype": "Link", "options": "Employee Evaluation", "width": 140},
		{"fieldname": "employee_name", "label": _("Employee"), "fieldtype": "Data", "width": 200},
		{"fieldname": "designation", "label": _("Designation"), "fieldtype": "Data", "width": 170},
		{"fieldname": "department", "label": _("Department"), "fieldtype": "Data", "width": 150},
		{"fieldname": "evaluator_name", "label": _("Evaluator"), "fieldtype": "Data", "width": 170},
		{"fieldname": "from_date", "label": _("From"), "fieldtype": "Date", "width": 100},
		{"fieldname": "to_date", "label": _("To"), "fieldtype": "Date", "width": 100},
		{"fieldname": "role_score", "label": _("Role"), "fieldtype": "Float", "precision": 2, "width": 80},
		{"fieldname": "behavioral_score", "label": _("Behavioral"), "fieldtype": "Float", "precision": 2, "width": 90},
		{"fieldname": "overall_score", "label": _("Overall"), "fieldtype": "Float", "precision": 2, "width": 90},
		{"fieldname": "overall_percentage", "label": _("%"), "fieldtype": "Percent", "width": 80},
		{"fieldname": "performance_level", "label": _("Level"), "fieldtype": "Data", "width": 160},
	]
	counts = {lvl: 0 for lvl in LEVELS}
	for e in evaluations:
		if e.performance_level in counts:
			counts[e.performance_level] += 1
	chart = {
		"data": {"labels": [_(l) for l in LEVELS], "datasets": [{"name": _("Employees"), "values": [counts[l] for l in LEVELS]}]},
		"type": "bar",
		"colors": ["#5b4bdb"],
	}
	scores = [flt(e.overall_score) for e in evaluations if e.overall_score]
	summary = [
		{"label": _("Evaluations"), "value": len(evaluations), "datatype": "Int"},
		{"label": _("Average Score"), "value": flt(sum(scores) / len(scores), 2) if scores else 0, "datatype": "Float"},
		{"label": _("Strong or Above"), "value": counts["Outstanding"] + counts["Strong"], "datatype": "Int", "indicator": "Green"},
		{"label": _("Below Expectations"), "value": counts["Needs Improvement"] + counts["Unsatisfactory"], "datatype": "Int", "indicator": "Red"},
	]
	return columns, evaluations, None, chart, summary


def criterion_view(evaluations):
	columns = [
		{"fieldname": "section", "label": _("Section"), "fieldtype": "Data", "width": 110},
		{"fieldname": "criterion", "label": _("Criterion"), "fieldtype": "Data", "width": 320},
		{"fieldname": "count", "label": _("Rated"), "fieldtype": "Int", "width": 80},
		{"fieldname": "na", "label": _("N/A"), "fieldtype": "Int", "width": 70},
		{"fieldname": "average", "label": _("Average"), "fieldtype": "Float", "precision": 2, "width": 100},
		{"fieldname": "low", "label": _("Rated 1–2"), "fieldtype": "Int", "width": 90},
		{"fieldname": "high", "label": _("Rated 4–5"), "fieldtype": "Int", "width": 90},
	]
	names = [e.name for e in evaluations]
	if not names:
		return columns, []
	rows = frappe.get_all(
		"Employee Evaluation Rating",
		filters={"parent": ["in", names], "parenttype": "Employee Evaluation"},
		fields=["parentfield", "criterion", "rating"],
	)
	agg = {}
	for r in rows:
		key = (r.parentfield, r.criterion)
		a = agg.setdefault(key, {"section": _("Role") if r.parentfield == "role_criteria" else _("Behavioral"),
			"criterion": r.criterion, "count": 0, "na": 0, "total": 0, "low": 0, "high": 0})
		if r.rating == "N/A":
			a["na"] += 1
		elif (r.rating or "").isdigit():
			v = int(r.rating)
			a["count"] += 1
			a["total"] += v
			a["low"] += v <= 2
			a["high"] += v >= 4
	data = []
	for a in agg.values():
		a["average"] = flt(a.pop("total") / a["count"], 2) if a["count"] else 0
		data.append(a)
	data.sort(key=lambda x: (x["section"], x["average"]))
	return columns, data
