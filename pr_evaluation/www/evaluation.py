import frappe

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=" + frappe.utils.quote(frappe.request.path)
		raise frappe.Redirect

	from pr_evaluation.utils import can_open_app

	if not can_open_app():
		frappe.throw(
			frappe._("Evaluations are available to managers only. Ask HR if you need access."),
			frappe.PermissionError,
			title=frappe._("Not Permitted"),
		)

	csrf_token = frappe.sessions.get_csrf_token()
	frappe.db.commit()  # nosemgrep: persist the csrf token for this session
	context.csrf_token = csrf_token
	context.lang = frappe.local.lang or "ar"
	return context
