# Copyright (c) 2026, PR Arabia and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, cint, flt, getdate, today

from pr_evaluation.utils import (
	can_evaluate,
	combine,
	employee_role,
	ensure_evaluator,
	template_for_employee,
	get_settings,
	is_hr,
	performance_level,
	rating_value,
	section_score,
)


def label(row):
	"""Display name of a rated row: a criterion, or "Project — Task" for project tasks."""
	if row.doctype == "Evaluation Project Task":
		return f"{row.project} — {row.task}"
	return row.criterion


class EmployeeEvaluation(Document):
	def validate(self):
		ensure_evaluator(self)
		self.validate_dates()
		self.validate_team()
		self.validate_overlap()
		if self.docstatus == 0:
			self.job_title, self.evaluation_department = employee_role(self.employee)
		self.evaluation_basis = self.evaluation_basis or "Role"
		if self.is_project_based():
			self.role_criteria = []
		elif not self.template:
			self.template = template_for_employee(self.employee, self.designation)
			if not self.template:
				frappe.throw(_("Choose a role template, or evaluate this employee by projects."))
		if not self.behavioral_template:
			self.behavioral_template = get_settings().behavioral_template
		if (not self.is_project_based() and not self.role_criteria) or not self.behavioral_criteria:
			self.load_criteria()
		for t in self.project_tasks:
			t.project, t.task = (t.project or "").strip(), (t.task or "").strip()
			t.weight = flt(t.weight) or 1
		self.calculate()
		self.sync_action_plan()

	def before_submit(self):
		if self.is_project_based() and not self.project_tasks:
			frappe.throw(_("Add at least one project task, or evaluate this employee by role."), title=_("No Projects"))
		pending = [label(r) for r in self.all_rows() if not r.rating]
		if pending:
			frappe.throw(
				_("Please rate every criterion (or mark it N/A) before submitting. Missing: {0}").format(
					", ".join(pending[:5]) + ("…" if len(pending) > 5 else "")
				),
				title=_("Incomplete Evaluation"),
			)
		if not self.rated_count:
			frappe.throw(_("At least one criterion must have a rating."))
		threshold = cint(get_settings().low_score_threshold) or 2
		missing = [
			label(r) for r in self.all_rows()
			if rating_value(r) is not None and rating_value(r) <= threshold and not (r.evidence or "").strip()
		]
		if missing:
			frappe.throw(
				_("Low ratings need written evidence. Add evidence for: {0}").format(", ".join(missing)),
				title=_("Evidence Required"),
			)
		incomplete = [a.criterion for a in self.action_plan if not (a.action or "").strip()]
		if incomplete:
			frappe.throw(
				_("Complete the action (support / training) for each action plan row: {0}").format(", ".join(incomplete)),
				title=_("Action Plan Incomplete"),
			)

	def on_submit(self):
		self.update_cycle()

	def on_cancel(self):
		self.update_cycle()

	def on_trash(self):
		if self.evaluation_cycle:
			frappe.db.set_value(
				"Evaluation Cycle Employee",
				{"parent": self.evaluation_cycle, "evaluation": self.name},
				{"evaluation": None, "evaluation_status": None, "overall_score": 0},
			)

	def on_update(self):
		self.update_cycle()

	# ------------------------------------------------------------ validation

	def validate_dates(self):
		if getdate(self.from_date) > getdate(self.to_date):
			frappe.throw(_("From Date cannot be after To Date."))

	def validate_team(self):
		if self.employee == self.evaluator:
			frappe.throw(_("A manager cannot evaluate themselves."))
		if is_hr() or frappe.session.user == "Administrator":
			return
		if not can_evaluate(self.evaluator, self.employee):
			frappe.throw(
				_("{0} is not in your team (Reports To), so you cannot evaluate them.").format(
					frappe.bold(self.employee_name or self.employee)
				)
			)

	def validate_overlap(self):
		if not cint(get_settings().prevent_overlap):
			return
		clash = frappe.db.get_value(
			"Employee Evaluation",
			{
				"employee": self.employee,
				"name": ["!=", self.name],
				"docstatus": ["<", 2],
				"from_date": ["<=", self.to_date],
				"to_date": [">=", self.from_date],
			},
			["name", "from_date", "to_date"],
			as_dict=True,
		)
		if clash:
			frappe.throw(
				_("{0} already has evaluation {1} for an overlapping period ({2} – {3}).").format(
					frappe.bold(self.employee_name),
					frappe.utils.get_link_to_form("Employee Evaluation", clash.name),
					frappe.format(clash.from_date, "Date"),
					frappe.format(clash.to_date, "Date"),
				)
			)

	# ------------------------------------------------------------ criteria

	def is_project_based(self):
		return self.evaluation_basis == "Projects"

	def job_rows(self):
		return list(self.project_tasks or []) if self.is_project_based() else list(self.role_criteria or [])

	def all_rows(self):
		return self.job_rows() + list(self.behavioral_criteria or [])

	@frappe.whitelist()
	def load_criteria(self):
		"""(Re)build criteria rows from the templates, keeping ratings already given."""
		existing = {(r.parentfield, r.criterion): r for r in list(self.role_criteria or []) + list(self.behavioral_criteria or [])}
		role_template = None if self.is_project_based() else self.template
		for table, template in (("role_criteria", role_template), ("behavioral_criteria", self.behavioral_template)):
			self.set(table, [])
			if not template:
				continue
			for c in frappe.get_doc("Evaluation Template", template).criteria:
				old = existing.get((table, c.criterion))
				self.append(
					table,
					{
						"criterion": c.criterion,
						"description": c.description,
						"weight": flt(c.weight) or 1,
						"rating": old.rating if old else None,
						"evidence": old.evidence if old else None,
					},
				)
		return self

	def calculate(self):
		settings = get_settings()
		self.role_weight = flt(settings.role_weight)
		self.behavioral_weight = flt(settings.behavioral_weight)
		if not self.behavioral_criteria:
			self.role_weight, self.behavioral_weight = 100, 0

		self.role_score = flt(section_score(self.job_rows()), 2)
		self.behavioral_score = flt(section_score(self.behavioral_criteria), 2)
		self.overall_score = flt(
			combine(self.role_score, self.behavioral_score, self.role_weight, self.behavioral_weight), 2
		)
		self.overall_percentage = flt(self.overall_score / 5 * 100, 1)
		self.performance_level = performance_level(self.overall_score) if self.overall_score else ""

		rows = self.all_rows()
		self.na_count = len([r for r in rows if r.rating == "N/A"])
		self.rated_count = len([r for r in rows if rating_value(r) is not None])
		self.pending_count = len([r for r in rows if not r.rating])

	def sync_action_plan(self):
		"""Ensure every low-scored criterion has an action plan row (rows are never removed automatically)."""
		settings = get_settings()
		threshold = cint(settings.low_score_threshold) or 2
		review = add_days(today(), cint(settings.review_after_days) or 60)
		planned = {a.criterion: a for a in self.action_plan}
		for r in self.all_rows():
			val = rating_value(r)
			if val is None or val > threshold:
				continue
			row = planned.get(label(r))
			if row:
				row.rating = str(val)
				if not row.evidence:
					row.evidence = r.evidence
				continue
			self.append(
				"action_plan",
				{
					"criterion": label(r),
					"rating": str(val),
					"evidence": r.evidence,
					"owner_name": self.evaluator_name,
					"review_date": review,
					"status": "Open",
				},
			)

	def update_cycle(self):
		if not self.evaluation_cycle or not frappe.db.exists("Evaluation Cycle", self.evaluation_cycle):
			return
		cycle = frappe.get_doc("Evaluation Cycle", self.evaluation_cycle)
		cycle.refresh_progress(save=True)
