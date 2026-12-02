# Copyright (c) 2026, PR Arabia and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class EvaluationTemplate(Document):
	def validate(self):
		seen = set()
		for c in self.criteria:
			key = (c.criterion or "").strip().lower()
			if key in seen:
				frappe.throw(_("Criterion {0} is listed twice.").format(frappe.bold(c.criterion)))
			seen.add(key)
			if flt(c.weight) <= 0:
				c.weight = 1
		self.total_weight = sum(flt(c.weight) for c in self.criteria)
		if self.template_type in ("Behavioral", "Project"):
			self.designations = []
		self.validate_designations()

	def validate_designations(self):
		for d in self.designations:
			other = frappe.db.sql(
				"""select t.name from `tabEvaluation Template` t
				join `tabEvaluation Template Designation` d on d.parent = t.name
				where d.designation = %s and t.name != %s and t.is_active = 1 and t.template_type = 'Role'""",
				(d.designation, self.name or ""),
			)
			if other and self.is_active:
				frappe.throw(
					_("Designation {0} is already linked to template {1}.").format(
						frappe.bold(d.designation), frappe.bold(other[0][0])
					)
				)
