frappe.query_reports["Evaluation Analysis"] = {
	filters: [
		{ fieldname: "view", label: __("View"), fieldtype: "Select", options: ["By Employee", "By Criterion"], default: "By Employee" },
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.year_start() },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", default: frappe.datetime.year_end() },
		{ fieldname: "status", label: __("Status"), fieldtype: "Select", options: ["Submitted", "Draft and Submitted"], default: "Submitted" },
		{ fieldname: "department", label: __("Department"), fieldtype: "Link", options: "Department" },
		{ fieldname: "evaluator", label: __("Evaluator"), fieldtype: "Link", options: "Employee", ignore_user_permissions: 1 },
		{ fieldname: "template", label: __("Role Template"), fieldtype: "Link", options: "Evaluation Template" },
		{ fieldname: "evaluation_cycle", label: __("Evaluation Cycle"), fieldtype: "Link", options: "Evaluation Cycle" },
		{
			fieldname: "performance_level", label: __("Level"), fieldtype: "Select",
			options: ["", "Outstanding", "Strong", "Meets Expectations", "Needs Improvement", "Unsatisfactory"],
		},
	],
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		const colors = { Outstanding: "#0f9d58", Strong: "#34a853", "Meets Expectations": "#c49000",
			"Needs Improvement": "#f57c00", Unsatisfactory: "#d93025" };
		if (column.fieldname === "performance_level" && data && colors[data.performance_level]) {
			value = `<span style="color:${colors[data.performance_level]};font-weight:600">${value}</span>`;
		}
		if (column.fieldname === "average" && data) {
			const c = data.average >= 3.5 ? "#34a853" : data.average < 2.5 ? "#d93025" : "#c49000";
			value = `<span style="color:${c};font-weight:600">${value}</span>`;
		}
		return value;
	},
};
