frappe.listview_settings["Evaluation Cycle"] = {
	add_fields: ["status", "completed_count", "total_employees"],
	get_indicator(doc) {
		const color = { Draft: "gray", "In Progress": "orange", Completed: "green" }[doc.status] || "gray";
		return [__(doc.status), color, "status,=," + doc.status];
	},
	onload(list) {
		list.page.add_inner_button(__("Evaluation Hub"), () => (window.location.href = "/evaluation"));
	},
};
