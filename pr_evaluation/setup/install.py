"""Seed roles, role templates (from Role_Based_Evaluation_Criteria_Enhanced V03) and settings."""

import json
import os

import frappe

# Template name -> existing Designation names it should apply to (besides an exact-name match).
DESIGNATION_ALIASES = {
	"PR Account Manager": ["Account Manager"],
	"Senior Media Relations Specialist": ["Media Relations Senior Specialist"],
}


def after_install():
	ensure_role()
	seed_templates()
	seed_settings()
	seed_feedback_points()
	frappe.db.commit()


def ensure_role():
	for role in ("Evaluation Admin", "Evaluation Viewer"):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)


def clean_name(name):
	return name.replace(" / ", " - ").replace("/", "-")


def load_templates():
	with open(os.path.join(os.path.dirname(__file__), "templates.json")) as f:
		return json.load(f)


def seed_templates(overwrite=False):
	for t in load_templates():
		name = clean_name(t["template_name"])
		if frappe.db.exists("Evaluation Template", name):
			if not overwrite:
				continue
			frappe.delete_doc("Evaluation Template", name, ignore_permissions=True, force=True)

		designations = []
		if t["template_type"] == "Role":
			for candidate in [t["template_name"], name] + DESIGNATION_ALIASES.get(name, []):
				if frappe.db.exists("Designation", candidate) and candidate not in designations:
					designations.append(candidate)

		frappe.get_doc(
			{
				"doctype": "Evaluation Template",
				"template_name": name,
				"template_type": t["template_type"],
				"focus": t["focus"],
				"is_active": 1,
				"designations": [{"designation": d} for d in designations],
				"criteria": t["criteria"],
			}
		).insert(ignore_permissions=True)


def seed_settings():
	s = frappe.get_doc("Evaluation Settings")
	s.role_weight = s.role_weight or 75
	s.behavioral_weight = s.behavioral_weight or 25
	if not s.behavioral_template and frappe.db.exists("Evaluation Template", "General Factors (Behavioral)"):
		s.behavioral_template = "General Factors (Behavioral)"
	if not s.get("project_template") and frappe.db.exists("Evaluation Template", "Project Criteria"):
		s.project_template = "Project Criteria"
	s.low_score_threshold = s.low_score_threshold or 2
	s.review_after_days = s.review_after_days or 60
	s.save(ignore_permissions=True)


def seed_feedback_points():
	"""Strength / improvement suggestions carried over from the previous evaluation system."""
	with open(os.path.join(os.path.dirname(__file__), "feedback_points.json")) as f:
		points = json.load(f)
	for p in points:
		if not frappe.db.exists("Evaluation Feedback Point", p["label"]):
			frappe.get_doc({"doctype": "Evaluation Feedback Point", "is_active": 1, **p}).insert(ignore_permissions=True)
