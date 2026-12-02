from pr_evaluation.setup.install import seed_settings, seed_templates


def execute():
	seed_templates()  # only creates templates that do not exist yet (adds "Project Criteria")
	seed_settings()
