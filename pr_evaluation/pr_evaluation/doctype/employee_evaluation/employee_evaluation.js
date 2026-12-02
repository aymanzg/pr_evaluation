// Copyright (c) 2026, PR Arabia and contributors
// For license information, please see license.txt

const PRE_LEVELS = [
	[4.5, "Outstanding", "#0f9d58"],
	[3.5, "Strong", "#34a853"],
	[2.5, "Meets Expectations", "#f4b400"],
	[1.5, "Needs Improvement", "#f57c00"],
	[0.01, "Unsatisfactory", "#d93025"],
];

const PRE_SCALE = {
	5: "Outstanding",
	4: "Strong",
	3: "Meets Expectations",
	2: "Needs Improvement",
	1: "Unsatisfactory",
};

frappe.ui.form.on("Employee Evaluation", {
	setup(frm) {
		frm.set_query("template", () => ({ filters: { template_type: "Role", is_active: 1 } }));
		frm.set_query("behavioral_template", () => ({ filters: { template_type: "Behavioral", is_active: 1 } }));
	},

	onload(frm) {
		if (!window.__pre_threshold) {
			frappe.db.get_single_value("Evaluation Settings", "low_score_threshold").then((v) => {
				window.__pre_threshold = cint(v) || 2;
			});
		}
	},

	refresh(frm) {
		frm.toggle_display(["section_role", "section_behavioral"], false);
		pre_render_board(frm);

		if (frm.doc.docstatus === 0 && !frm.is_new()) {
			frm.add_custom_button(__("Reload Criteria from Templates"), () => {
				frappe.confirm(
					__("Rebuild the criteria from the selected templates? Ratings for criteria that still exist are kept."),
					() => frm.call("load_criteria").then(() => frm.dirty() || frm.refresh())
				);
			}, __("Actions"));
		}
		if (frm.doc.evaluation_cycle) {
			frm.add_custom_button(__("Open Cycle"), () =>
				frappe.set_route("Form", "Evaluation Cycle", frm.doc.evaluation_cycle)
			);
		}
		if (!frm.is_new()) {
			frm.add_custom_button(__("Open in Evaluations App"), () => (window.location.href = `/evaluation/e/${frm.doc.name}`)).addClass("btn-primary");
		}
	},

	template(frm) {
		if (frm.doc.docstatus === 0 && frm.doc.template) {
			frm.call("load_criteria").then(() => pre_render_board(frm));
		}
	},
	behavioral_template(frm) {
		frm.trigger("template");
	},
});

// ------------------------------------------------------------------ helpers

function pre_val(row) {
	const n = parseInt(row.rating, 10);
	return isNaN(n) ? null : n;
}

function pre_section(rows) {
	let tw = 0, t = 0;
	(rows || []).forEach((r) => {
		const v = pre_val(r);
		if (v === null) return;
		const w = flt(r.weight) || 1;
		tw += w;
		t += v * w;
	});
	return tw ? t / tw : 0;
}

function pre_scores(frm) {
	const d = frm.doc;
	const role = pre_section(d.role_criteria);
	const beh = pre_section(d.behavioral_criteria);
	let rw = flt(d.role_weight || 75), bw = flt(d.behavioral_weight || 25);
	if (!(d.behavioral_criteria || []).length) { rw = 100; bw = 0; }
	const parts = [];
	if (role) parts.push([role, rw]);
	if (beh) parts.push([beh, bw]);
	const ws = parts.reduce((a, p) => a + p[1], 0);
	const overall = ws ? parts.reduce((a, p) => a + p[0] * p[1], 0) / ws : 0;
	const all = (d.role_criteria || []).concat(d.behavioral_criteria || []);
	return {
		role, beh, overall, rw, bw,
		total: all.length,
		rated: all.filter((r) => r.rating).length,
		level: PRE_LEVELS.find((l) => overall >= l[0]) || null,
	};
}

function pre_threshold() {
	return window.__pre_threshold || 2;
}

// ------------------------------------------------------------------ board

function pre_render_board(frm) {
	const wrapper = frm.get_field("rating_html").$wrapper;
	if (frm.is_new() && !(frm.doc.role_criteria || []).length) {
		wrapper.html(`<div class="pre-empty">${__("Save the evaluation to load the criteria for this employee's role.")}</div>`);
		return;
	}
	const readonly = frm.doc.docstatus !== 0;
	const esc = frappe.utils.escape_html;

	const section = (table, title, weight) => {
		const rows = frm.doc[table] || [];
		if (!rows.length) return "";
		return `
		<div class="pre-section" data-table="${table}">
			<div class="pre-section-head">
				<h4>${esc(title)}</h4>
				<span class="pre-chip">${__("Weight")} ${weight}%</span>
				<span class="pre-section-score" data-score="${table}"></span>
			</div>
			${rows.map((r, i) => `
			<div class="pre-card" data-table="${table}" data-name="${r.name}">
				<div class="pre-card-top">
					<div class="pre-card-title">
						<span class="pre-idx">${i + 1}</span>
						<div>
							<div class="pre-crit">${esc(__(r.criterion))}</div>
							<div class="pre-desc">${esc(r.description || "")}</div>
						</div>
					</div>
					<div class="pre-rate ${readonly ? "is-readonly" : ""}">
						${["N/A", "1", "2", "3", "4", "5"].map((v) => `
							<button type="button" class="pre-btn pre-btn-${v === "N/A" ? "na" : v} ${r.rating === v ? "active" : ""}"
								data-value="${v}" title="${v === "N/A" ? __("No evidence for this period") : __(PRE_SCALE[v])}"
								${readonly ? "disabled" : ""}>${v === "N/A" ? __("N/A") : v}</button>`).join("")}
					</div>
				</div>
				<div class="pre-evidence ${pre_val(r) !== null && pre_val(r) <= pre_threshold() ? "need" : ""}">
					${readonly
						? (r.evidence ? `<div class="pre-evidence-ro">${esc(r.evidence)}</div>` : "")
						: `<textarea rows="1" placeholder="${__("Evidence / comment (required for ratings 1–2)")}">${esc(r.evidence || "")}</textarea>`}
				</div>
			</div>`).join("")}
		</div>`;
	};

	wrapper.html(`
		<div class="pre-board">
			<div class="pre-main">
				<div class="pre-scale">
					${[5, 4, 3, 2, 1].map((v) => `<span class="pre-scale-item"><b class="pre-dot pre-btn-${v}">${v}</b>${__(PRE_SCALE[v])}</span>`).join("")}
					<span class="pre-scale-item"><b class="pre-dot pre-btn-na">N/A</b>${__("No evidence")}</span>
				</div>
				${section("role_criteria", __("Role Criteria") + (frm.doc.template ? " — " + __(frm.doc.template) : ""), pre_scores(frm).rw)}
				${section("behavioral_criteria", __("General Factors / Behavioral"), pre_scores(frm).bw)}
			</div>
			<div class="pre-side">
				<div class="pre-score-card">
					<div class="pre-gauge"><svg viewBox="0 0 120 120">
						<circle cx="60" cy="60" r="52" class="pre-gauge-bg"/>
						<circle cx="60" cy="60" r="52" class="pre-gauge-fg" transform="rotate(-90 60 60)"/>
					</svg>
					<div class="pre-gauge-text"><span class="pre-overall">–</span><small>/ 5</small></div></div>
					<div class="pre-level">–</div>
					<div class="pre-sub">
						<div><span>${__("Role Criteria")}</span><b data-k="role">–</b></div>
						<div><span>${__("Behavioral")}</span><b data-k="beh">–</b></div>
						<div><span>${__("Percentage")}</span><b data-k="pct">–</b></div>
					</div>
					<div class="pre-progress"><div class="pre-progress-bar"></div></div>
					<div class="pre-progress-text"></div>
				</div>
			</div>
		</div>`);

	pre_update_summary(frm);
	if (readonly) return;

	wrapper.find(".pre-btn").on("click", function () {
		const $card = $(this).closest(".pre-card");
		const row = locals["Employee Evaluation Rating"][$card.data("name")];
		const value = $(this).data("value").toString();
		const next = row.rating === value ? "" : value;
		frappe.model.set_value(row.doctype, row.name, "rating", next);
		$card.find(".pre-btn").removeClass("active");
		if (next) $(this).addClass("active");
		const v = parseInt(next, 10);
		$card.find(".pre-evidence").toggleClass("need", !isNaN(v) && v <= pre_threshold());
		if (!isNaN(v) && v <= pre_threshold()) $card.find("textarea").trigger("focus");
		pre_update_summary(frm);
	});
	wrapper.find(".pre-card textarea").on("input", function () {
		this.style.height = "auto";
		this.style.height = this.scrollHeight + "px";
	}).on("change", function () {
		const row = locals["Employee Evaluation Rating"][$(this).closest(".pre-card").data("name")];
		frappe.model.set_value(row.doctype, row.name, "evidence", $(this).val());
	}).each(function () {
		this.style.height = "auto";
		this.style.height = Math.max(this.scrollHeight, 34) + "px";
	});
}

function pre_update_summary(frm) {
	const w = frm.get_field("rating_html").$wrapper;
	const s = pre_scores(frm);
	const fmt = (v) => (v ? v.toFixed(2) : "–");
	w.find(".pre-overall").text(fmt(s.overall));
	w.find('[data-k="role"]').text(fmt(s.role));
	w.find('[data-k="beh"]').text(fmt(s.beh));
	w.find('[data-k="pct"]').text(s.overall ? (s.overall / 5 * 100).toFixed(1) + "%" : "–");
	w.find('[data-score="role_criteria"]').text(s.role ? s.role.toFixed(2) + " / 5" : "");
	w.find('[data-score="behavioral_criteria"]').text(s.beh ? s.beh.toFixed(2) + " / 5" : "");
	const color = s.level ? s.level[2] : "var(--gray-400)";
	w.find(".pre-level").text(s.level ? __(s.level[1]) : __("Not rated yet")).css("color", color);
	const c = 2 * Math.PI * 52;
	w.find(".pre-gauge-fg").css({
		"stroke-dasharray": c,
		"stroke-dashoffset": c * (1 - s.overall / 5),
		stroke: color,
	});
	const pct = s.total ? (s.rated / s.total) * 100 : 0;
	w.find(".pre-progress-bar").css("width", pct + "%");
	w.find(".pre-progress-text").text(__("{0} of {1} criteria rated", [s.rated, s.total]));
}
