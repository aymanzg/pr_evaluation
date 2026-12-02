# Copyright (c) 2026, PR Arabia and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate, nowdate

from pr_evaluation.utils import (
	CALENDAR_PERIODS,
	can_evaluate,
	employee_role,
	ensure_evaluator,
	template_for_employee,
	get_reports,
	get_settings,
	is_hr,
	period_dates,
)


class EvaluationCycle(Document):
	def validate(self):
		ensure_evaluator(self)
		if self.period in CALENDAR_PERIODS:
			# calendar periods always follow the chosen year
			self.period_year = cint(self.period_year) or getdate(self.from_date or nowdate()).year
			self.from_date, self.to_date = period_dates(self.period, self.period_year)
		elif self.period and self.period != "Custom" and (not self.from_date or not self.to_date):
			self.from_date, self.to_date = period_dates(self.period)
		if getdate(self.from_date) > getdate(self.to_date):
			frappe.throw(_("From Date cannot be after To Date."))
		self.validate_employees()
		self.refresh_progress()

	def validate_employees(self):
		seen = set()
		hr = is_hr() or frappe.session.user == "Administrator"
		for row in self.employees:
			if row.employee in seen:
				frappe.throw(_("Row {0}: {1} is listed twice.").format(row.idx, row.employee_name or row.employee))
			seen.add(row.employee)
			if row.employee == self.evaluator:
				frappe.throw(_("Row {0}: a manager cannot evaluate themselves.").format(row.idx))
			if not hr and not can_evaluate(self.evaluator, row.employee):
				frappe.throw(_("Row {0}: {1} is not in your team.").format(row.idx, row.employee_name or row.employee))
			row.designation = employee_role(row.employee)[0]
			row.evaluation_basis = row.evaluation_basis or "Role"
			if row.evaluation_basis == "Role" and not row.template:
				row.template = template_for_employee(row.employee)

	def on_trash(self):
		linked = frappe.get_all(
			"Employee Evaluation", filters={"evaluation_cycle": self.name, "docstatus": 1}, pluck="name"
		)
		if linked:
			frappe.throw(_("This cycle has submitted evaluations and cannot be deleted."))
		for name in frappe.get_all("Employee Evaluation", filters={"evaluation_cycle": self.name}, pluck="name"):
			frappe.delete_doc("Employee Evaluation", name, ignore_permissions=True)

	# ------------------------------------------------------------ actions

	@frappe.whitelist()
	def get_team(self):
		"""Fill the employees table with the evaluator's team."""
		ensure_evaluator(self)
		include_indirect = cint(get_settings().allow_indirect_reports)
		existing = {r.employee for r in self.employees}
		for emp in get_reports(self.evaluator, include_indirect):
			if emp in existing:
				continue
			self.append(
				"employees",
				{
					"employee": emp,
					"employee_name": frappe.db.get_value("Employee", emp, "employee_name"),
					"designation": employee_role(emp)[0],
					"template": template_for_employee(emp),
				},
			)
		return self

	@frappe.whitelist()
	def create_evaluations(self):
		"""Create a draft Employee Evaluation for every row that does not have one yet."""
		if self.is_new():
			self.insert()
		created, skipped = 0, []
		behavioral = get_settings().behavioral_template
		for row in self.employees:
			if row.evaluation and frappe.db.exists("Employee Evaluation", row.evaluation):
				continue
			if row.evaluation_basis != "Projects" and not row.template:
				skipped.append(_("{0} (no role template)").format(row.employee_name))
				continue
			ev = frappe.get_doc(
				{
					"doctype": "Employee Evaluation",
					"employee": row.employee,
					"evaluator": self.evaluator,
					"evaluation_cycle": self.name,
					"from_date": self.from_date,
					"to_date": self.to_date,
					"evaluation_basis": row.evaluation_basis or "Role",
					"template": row.template,
					"behavioral_template": behavioral,
				}
			)
			try:
				ev.insert()
			except frappe.ValidationError as e:
				frappe.clear_last_message()
				skipped.append(f"{row.employee_name}: {e}")
				continue
			row.evaluation = ev.name
			created += 1
		self.refresh_progress()
		self.save()
		return {"created": created, "skipped": skipped}

	def refresh_progress(self, save=False):
		scores, done = [], 0
		for row in self.employees:
			if not row.evaluation:
				row.evaluation_status, row.overall_score = None, 0
				continue
			ev = frappe.db.get_value(
				"Employee Evaluation", row.evaluation, ["docstatus", "overall_score", "pending_count"], as_dict=True
			)
			if not ev:
				row.evaluation, row.evaluation_status, row.overall_score = None, None, 0
				continue
			row.overall_score = ev.overall_score
			if ev.docstatus == 1:
				row.evaluation_status = "Submitted"
				done += 1
				scores.append(flt(ev.overall_score))
			elif ev.docstatus == 2:
				row.evaluation_status = "Cancelled"
			else:
				row.evaluation_status = "Draft" if ev.pending_count else "Ready to Submit"

		self.total_employees = len(self.employees)
		self.completed_count = done
		self.average_score = flt(sum(scores) / len(scores), 2) if scores else 0
		if self.total_employees and done == self.total_employees:
			self.status = "Completed"
		elif any(r.evaluation for r in self.employees):
			self.status = "In Progress"
		else:
			self.status = "Draft"

		if save:
			for row in self.employees:
				row.db_update()
			self.db_set(
				{
					"total_employees": self.total_employees,
					"completed_count": self.completed_count,
					"average_score": self.average_score,
					"status": self.status,
				},
				update_modified=False,
			)
