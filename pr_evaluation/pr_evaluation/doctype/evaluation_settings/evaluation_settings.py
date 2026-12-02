# Copyright (c) 2026, PR Arabia and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class EvaluationSettings(Document):
	def validate(self):
		if abs(flt(self.role_weight) + flt(self.behavioral_weight) - 100) > 0.01:
			frappe.throw(_("Role Criteria Weight and Behavioral Weight must add up to 100%."))
		if not 1 <= (self.low_score_threshold or 0) <= 4:
			frappe.throw(_("Low Score Threshold must be between 1 and 4."))
