frappe.pages["evaluation-hub"].on_page_load = function (wrapper) {
	// The full experience lives in the standalone app at /evaluation.
	if (!frappe.route_options || !frappe.route_options.classic) {
		window.location.href = "/evaluation";
		return;
	}
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Evaluation Hub"),
		single_column: true,
	});
	wrapper.hub = new EvaluationHub(page, wrapper);
};

frappe.pages["evaluation-hub"].on_page_show = function (wrapper) {
	if (!wrapper.hub) return (window.location.href = "/evaluation");
	wrapper.hub && wrapper.hub.load();
};

const HUB_LEVEL_COLORS = {
	Outstanding: "#0f9d58",
	Strong: "#34a853",
	"Meets Expectations": "#f4b400",
	"Needs Improvement": "#f57c00",
	Unsatisfactory: "#d93025",
};

class EvaluationHub {
	constructor(page, wrapper) {
		this.page = page;
		this.wrapper = $(wrapper);
		this.evaluator = null;
		this.filter = "all";
		this.$body = $(`<div class="pre-hub"></div>`).appendTo(page.main);

		page.set_primary_action(__("New Evaluation"), () => this.new_evaluation_dialog(), "add");
		page.add_menu_item(__("Evaluation Cycles"), () => frappe.set_route("List", "Evaluation Cycle"));
		page.add_menu_item(__("All Evaluations"), () => frappe.set_route("List", "Employee Evaluation"));
		page.add_menu_item(__("Role Templates"), () => frappe.set_route("List", "Evaluation Template"));
		page.add_menu_item(__("Evaluation Analysis"), () => frappe.set_route("query-report", "Evaluation Analysis"));
		page.add_menu_item(__("Settings"), () => frappe.set_route("Form", "Evaluation Settings"));
	}

	load() {
		frappe
			.call("pr_evaluation.api.get_dashboard", { evaluator: this.evaluator })
			.then((r) => {
				this.data = r.message;
				this.setup_hr_selector();
				this.render();
			});
	}

	setup_hr_selector() {
		if (!this.data.is_hr || this.manager_field) return;
		this.manager_field = this.page.add_field({
			fieldname: "evaluator",
			label: __("Manager"),
			fieldtype: "Link",
			options: "Employee",
			default: this.data.evaluator,
			change: () => {
				const v = this.manager_field.get_value();
				if (v && v !== this.evaluator) {
					this.evaluator = v;
					this.load();
				}
			},
		});
		this.manager_field.df.ignore_user_permissions = 1;
	}

	render() {
		const d = this.data;
		const esc = frappe.utils.escape_html;
		if (!d.evaluator) {
			this.$body.html(`<div class="pre-empty-state">
				<div class="pre-empty-icon">👤</div>
				<h3>${__("No employee record")}</h3>
				<p>${__("Your user is not linked to an active Employee, so there is no team to evaluate.")}</p>
			</div>`);
			return;
		}
		const s = d.stats;
		const team = d.team.filter((e) => {
			if (this.filter === "pending") return !e.last || e.last.docstatus === 0;
			if (this.filter === "low") return e.last && e.last.docstatus === 1 && e.last.overall_score < 2.5;
			if (this.filter === "direct") return e.direct;
			return true;
		});

		this.$body.html(`
			<div class="pre-hero">
				<div>
					<div class="pre-hero-kicker">${__("Performance Evaluation")}</div>
					<h2>${esc(d.evaluator_name || "")}</h2>
					<div class="pre-hero-sub">${__("Rate your team against role-based criteria (1–5). Weights: role {0}% · behavioral {1}%",
						[d.settings.role_weight, d.settings.behavioral_weight])}</div>
				</div>
				<button class="btn btn-primary btn-new-eval">${frappe.utils.icon("add", "sm")} ${__("New Evaluation")}</button>
			</div>

			<div class="pre-stats">
				${this.stat(__("Team Members"), s.team_size, "users")}
				${this.stat(__("Drafts in Progress"), s.drafts, "edit")}
				${this.stat(__("Submitted This Year"), s.submitted_this_year, "check")}
				${this.stat(__("Average Score"), s.average_score ? s.average_score.toFixed(2) + " / 5" : "–", "star")}
			</div>

			<div class="pre-grid">
				<div class="pre-panel pre-team-panel">
					<div class="pre-panel-head">
						<h4>${__("My Team")}</h4>
						<div class="pre-tabs">
							${[["all", __("All")], ["direct", __("Direct")], ["pending", __("Not Evaluated / Draft")], ["low", __("Below Expectations")]]
								.map(([k, l]) => `<button class="pre-tab ${this.filter === k ? "active" : ""}" data-filter="${k}">${l}</button>`).join("")}
						</div>
					</div>
					${team.length ? `<div class="pre-team">${team.map((e) => this.member_card(e)).join("")}</div>`
						: `<div class="pre-empty">${__("No team members in this view.")}</div>`}
				</div>
				<div class="pre-panel pre-cycles-panel">
					<div class="pre-panel-head"><h4>${__("Evaluation Cycles")}</h4>
						<a class="pre-link" href="/app/evaluation-cycle">${__("View all")}</a></div>
					${d.cycles.length ? d.cycles.map((c) => this.cycle_row(c)).join("")
						: `<div class="pre-empty">${__("No cycles yet. Click New Evaluation to start one.")}</div>`}
					${Object.keys(s.levels || {}).length ? `
					<div class="pre-panel-head" style="margin-top:18px"><h4>${__("This Year's Distribution")}</h4></div>
					${this.distribution(s.levels)}` : ""}
				</div>
			</div>
		`);

		this.$body.find(".btn-new-eval").on("click", () => this.new_evaluation_dialog());
		this.$body.find(".pre-tab").on("click", (e) => {
			this.filter = $(e.currentTarget).data("filter");
			this.render();
		});
		this.$body.find("[data-open-eval]").on("click", (e) => {
			e.stopPropagation();
			frappe.set_route("Form", "Employee Evaluation", $(e.currentTarget).data("open-eval"));
		});
		this.$body.find("[data-evaluate]").on("click", (e) => {
			e.stopPropagation();
			const emp = $(e.currentTarget).data("evaluate");
			this.new_evaluation_dialog([emp]);
		});
		this.$body.find("[data-open-cycle]").on("click", (e) =>
			frappe.set_route("Form", "Evaluation Cycle", $(e.currentTarget).data("open-cycle"))
		);
	}

	stat(label, value, icon) {
		return `<div class="pre-stat">
			<div class="pre-stat-icon">${frappe.utils.icon(icon, "md")}</div>
			<div><div class="pre-stat-value">${value}</div><div class="pre-stat-label">${label}</div></div>
		</div>`;
	}

	member_card(e) {
		const esc = frappe.utils.escape_html;
		const last = e.last;
		let status = `<span class="pre-pill pre-pill-gray">${__("Not evaluated")}</span>`;
		let score = "";
		if (last && last.docstatus === 0) {
			const total = (last.rated_count || 0) + (last.pending_count || 0);
			status = `<span class="pre-pill pre-pill-blue">${__("Draft")} · ${last.rated_count || 0}/${total || "?"}</span>`;
		} else if (last && last.docstatus === 1) {
			const color = HUB_LEVEL_COLORS[last.performance_level] || "#888";
			status = `<span class="pre-pill" style="background:${color}1f;color:${color}">${__(last.performance_level)}</span>`;
			score = `<div class="pre-member-score" style="color:${color}">${flt(last.overall_score).toFixed(2)}</div>`;
		}
		const trend = e.trend === null || e.trend === undefined ? ""
			: `<span class="pre-trend ${e.trend >= 0 ? "up" : "down"}">${e.trend >= 0 ? "▲" : "▼"} ${Math.abs(e.trend).toFixed(2)}</span>`;
		const avatar = frappe.avatar(null, "avatar-medium", e.employee_name, e.image);
		const period = last ? `${frappe.datetime.str_to_user(last.from_date)} → ${frappe.datetime.str_to_user(last.to_date)}` : "";
		return `<div class="pre-member">
			<div class="pre-member-head">
				${avatar}
				<div class="pre-member-info">
					<div class="pre-member-name">${esc(e.employee_name)}</div>
					<div class="pre-member-role">${esc(e.designation || __("No designation"))}${e.direct ? "" : ` · <i>${__("indirect")}</i>`}</div>
				</div>
				${score}
			</div>
			<div class="pre-member-meta">${status} ${trend}</div>
			${this.sparkline(e.history)}
			<div class="pre-member-period">${period}</div>
			<div class="pre-member-actions">
				${last && last.docstatus === 0
					? `<button class="btn btn-xs btn-primary" data-open-eval="${last.name}">${__("Continue")}</button>`
					: `<button class="btn btn-xs btn-primary" data-evaluate="${e.name}">${__("Evaluate")}</button>`}
				${last && last.docstatus === 1 ? `<button class="btn btn-xs btn-default" data-open-eval="${last.name}">${__("View Last")}</button>` : ""}
				${e.template ? "" : `<span class="pre-warn" title="${__("No role template matches this designation; choose one when evaluating.")}">⚠ ${__("No template")}</span>`}
			</div>
		</div>`;
	}

	sparkline(history) {
		if (!history || history.length < 2) return "";
		const w = 120, h = 28, n = history.length;
		const pts = history.map((p, i) => `${(i / (n - 1)) * w},${h - (flt(p.score) / 5) * h}`).join(" ");
		return `<svg class="pre-spark" viewBox="0 -2 ${w} ${h + 4}" preserveAspectRatio="none"><polyline points="${pts}"/></svg>`;
	}

	cycle_row(c) {
		const pct = c.total_employees ? Math.round((c.completed_count / c.total_employees) * 100) : 0;
		const color = { Draft: "gray", "In Progress": "orange", Completed: "green" }[c.status];
		return `<div class="pre-cycle" data-open-cycle="${c.name}">
			<div class="pre-cycle-top">
				<b>${frappe.utils.escape_html(c.cycle_name)}</b>
				<span class="indicator-pill ${color}">${__(c.status)}</span>
			</div>
			<div class="pre-cycle-dates">${frappe.datetime.str_to_user(c.from_date)} → ${frappe.datetime.str_to_user(c.to_date)}</div>
			<div class="pre-progress"><div class="pre-progress-bar" style="width:${pct}%"></div></div>
			<div class="pre-cycle-foot">
				<span>${__("{0} of {1} submitted", [c.completed_count || 0, c.total_employees || 0])}</span>
				<span>${c.average_score ? __("Avg") + " " + flt(c.average_score).toFixed(2) : ""}</span>
			</div>
		</div>`;
	}

	distribution(levels) {
		const order = ["Outstanding", "Strong", "Meets Expectations", "Needs Improvement", "Unsatisfactory"];
		const total = Object.values(levels).reduce((a, b) => a + b, 0) || 1;
		return order.filter((l) => levels[l]).map((l) => `
			<div class="pre-dist">
				<span class="pre-dist-label">${__(l)}</span>
				<div class="pre-dist-bar"><div style="width:${(levels[l] / total) * 100}%;background:${HUB_LEVEL_COLORS[l]}"></div></div>
				<span class="pre-dist-count">${levels[l]}</span>
			</div>`).join("");
	}

	// -------------------------------------------------------------- wizard

	new_evaluation_dialog(preselect) {
		const d = this.data;
		if (!d.team.length) {
			frappe.msgprint(__("You have no team members (no employees report to you in the Employee record)."));
			return;
		}
		const presets = d.period_presets;
		const selected = new Set(preselect || d.team.filter((e) => !e.last || e.last.docstatus === 1).filter((e) => e.direct).map((e) => e.name));
		const today = frappe.datetime.get_today();

		const dialog = new frappe.ui.Dialog({
			title: __("New Evaluation"),
			size: "large",
			fields: [
				{
					fieldname: "period", fieldtype: "Select", label: __("Evaluation Period"), reqd: 1,
					options: [
						{ value: "Last 3 Months", label: __("Last 3 Months") },
						{ value: "Last 6 Months", label: __("Last 6 Months") },
						{ value: "Last 12 Months", label: __("Last 12 Months") },
						{ value: "Custom", label: __("Custom") },
					],
					default: "Last 3 Months",
					change: () => {
						const p = dialog.get_value("period");
						if (presets[p]) {
							dialog.set_value("from_date", presets[p][0]);
							dialog.set_value("to_date", presets[p][1]);
						}
						dialog.set_value("cycle_name", `${__(p)} — ${frappe.datetime.str_to_user(today)}`);
					},
				},
				{ fieldtype: "Column Break" },
				{ fieldname: "from_date", fieldtype: "Date", label: __("From Date"), reqd: 1, default: presets["Last 3 Months"][0] },
				{ fieldtype: "Column Break" },
				{ fieldname: "to_date", fieldtype: "Date", label: __("To Date"), reqd: 1, default: presets["Last 3 Months"][1] },
				{ fieldtype: "Section Break" },
				{ fieldname: "cycle_name", fieldtype: "Data", label: __("Cycle Name"), reqd: 1,
					default: `${__("Last 3 Months")} — ${frappe.datetime.str_to_user(today)}` },
				{ fieldtype: "Section Break", label: __("Employees to Evaluate") },
				{ fieldname: "team_html", fieldtype: "HTML" },
			],
			primary_action_label: __("Start Evaluation"),
			primary_action: (values) => {
				const rows = [];
				dialog.$wrapper.find(".pre-pick-row").each(function () {
					if ($(this).find("input[type=checkbox]").prop("checked")) {
						rows.push({ employee: $(this).data("employee"), template: $(this).find("select").val() || null });
					}
				});
				if (!rows.length) return frappe.msgprint(__("Select at least one employee."));
				const missing = rows.filter((r) => !r.template);
				if (missing.length) return frappe.msgprint(__("Choose a role template for every selected employee."));
				dialog.disable_primary_action();
				frappe.call({
					method: "pr_evaluation.api.start_cycle",
					args: {
						cycle_name: values.cycle_name,
						period: values.period,
						from_date: values.from_date,
						to_date: values.to_date,
						employees: rows,
						evaluator: this.evaluator,
					},
					freeze: true,
					freeze_message: __("Creating evaluations…"),
				}).then((r) => {
					dialog.hide();
					const m = r.message;
					if ((m.skipped || []).length) {
						frappe.msgprint({
							title: __("Some employees were skipped"),
							message: m.skipped.map(frappe.utils.escape_html).join("<br>"),
							indicator: "orange",
						});
					}
					frappe.show_alert({ message: __("{0} evaluation(s) created", [m.created]), indicator: "green" });
					if (m.created === 1 && m.first_evaluation) {
						frappe.set_route("Form", "Employee Evaluation", m.first_evaluation);
					} else {
						this.load();
					}
				}).always(() => dialog.enable_primary_action());
			},
		});

		const esc = frappe.utils.escape_html;
		const options = (current) => `<option value="">${__("— choose template —")}</option>` +
			d.templates.map((t) => `<option value="${esc(t)}" ${t === current ? "selected" : ""}>${esc(__(t))}</option>`).join("");
		dialog.fields_dict.team_html.$wrapper.html(`
			<div class="pre-pick-tools">
				<a class="pre-link" data-pick="all">${__("Select all")}</a> ·
				<a class="pre-link" data-pick="none">${__("Clear")}</a>
			</div>
			<div class="pre-pick">
				${d.team.map((e) => {
					const busy = e.last && e.last.docstatus === 0;
					return `<label class="pre-pick-row ${busy ? "busy" : ""}" data-employee="${e.name}">
						<input type="checkbox" ${selected.has(e.name) && !busy ? "checked" : ""} ${busy ? "disabled" : ""}>
						<span class="pre-pick-name">${esc(e.employee_name)}
							<small>${esc(e.designation || __("No designation"))}${busy ? " · " + __("has a draft evaluation") : ""}</small></span>
						<select class="form-control input-xs" ${busy ? "disabled" : ""}>${options(e.template)}</select>
					</label>`;
				}).join("")}
			</div>`);
		dialog.$wrapper.find("[data-pick]").on("click", (ev) => {
			const all = $(ev.currentTarget).data("pick") === "all";
			dialog.$wrapper.find(".pre-pick-row:not(.busy) input[type=checkbox]").prop("checked", all);
		});
		dialog.show();
	}
}
