frappe.listview_settings["Employee Evaluation"] = {
	add_fields: ["performance_level", "pending_count", "overall_score", "docstatus"],
	get_indicator(doc) {
		if (doc.docstatus === 2) return [__("Cancelled"), "red", "docstatus,=,2"];
		if (doc.docstatus === 1) {
			const colors = {
				Outstanding: "green",
				Strong: "green",
				"Meets Expectations": "yellow",
				"Needs Improvement": "orange",
				Unsatisfactory: "red",
			};
			return [__(doc.performance_level || "Submitted"), colors[doc.performance_level] || "blue",
				"performance_level,=," + doc.performance_level];
		}
		return doc.pending_count
			? [__("Draft"), "gray", "docstatus,=,0"]
			: [__("Ready to Submit"), "blue", "docstatus,=,0"];
	},
	onload(list) {
		list.page.add_inner_button(__("Evaluation Hub"), () => (window.location.href = "/evaluation"));
	},
};
