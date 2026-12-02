import { ref } from 'vue'

function initial() {
  try {
    const saved = JSON.parse(localStorage.getItem('eval:lang') || 'null')
    if (saved) return saved
  } catch (e) {
    /* ignore */
  }
  return document.documentElement.lang === 'en' ? 'en' : 'ar'
}

export const lang = ref(initial())

export function setLang(l) {
  lang.value = l
  try {
    localStorage.setItem('eval:lang', JSON.stringify(l))
  } catch (e) {
    /* ignore */
  }
  document.documentElement.lang = l
  document.documentElement.dir = l === 'ar' ? 'rtl' : 'ltr'
}

// English is the key; Arabic is the translation.
const AR = {
  // shell
  Evaluations: 'التقييمات',
  'Performance Evaluation': 'تقييم الأداء',
  'My Team': 'فريقي',
  'All Evaluations': 'كل التقييمات',
  Mine: 'الخاصة بي',
  'All company': 'كل الشركة',
  'Your own evaluations first; switch to see the whole company.': 'تقييماتك أولاً، ويمكنك التبديل لعرض تقييمات الشركة كلها.',
  Cycles: 'دورات التقييم',
  Analysis: 'التحليل',
  Templates: 'قوالب الأدوار',
  Settings: 'الإعدادات',
  'Open ERPNext desk': 'فتح واجهة ERPNext',
  'Light mode': 'الوضع الفاتح',
  'Dark mode': 'الوضع الداكن',
  Language: 'اللغة',
  'Something went wrong': 'حدث خطأ',
  Retry: 'إعادة المحاولة',
  Loading: 'جاري التحميل',
  Back: 'رجوع',
  Cancel: 'إلغاء',
  Save: 'حفظ',
  Saved: 'تم الحفظ',
  Saving: 'جاري الحفظ',
  Delete: 'حذف',
  Close: 'إغلاق',
  Search: 'بحث',
  All: 'الكل',
  Yes: 'نعم',
  No: 'لا',
  Add: 'إضافة',
  Remove: 'إزالة',
  Edit: 'تعديل',
  Open: 'فتح',
  Print: 'طباعة',
  'View as manager': 'عرض فريق مدير',
  'My own team': 'فريقي أنا',
  // home
  'Rate your team against role-based criteria from 1 to 5.': 'قيّم فريقك وفق معايير الدور من 1 إلى 5.',
  'Role {0}% · Behavioral {1}%': 'الدور {0}% · السلوكيات {1}%',
  'New Evaluation': 'تقييم جديد',
  'Team members': 'أعضاء الفريق',
  'Drafts in progress': 'مسودات قيد العمل',
  'Submitted this year': 'معتمدة هذا العام',
  'Average score': 'متوسط الدرجة',
  Direct: 'مباشر',
  Indirect: 'غير مباشر',
  'Needs evaluation': 'بحاجة لتقييم',
  'Below expectations': 'دون التوقعات',
  'No team members in this view.': 'لا يوجد أعضاء في هذا العرض.',
  'Not evaluated': 'لم يُقيَّم',
  Draft: 'مسودة',
  Submitted: 'معتمد',
  Cancelled: 'ملغى',
  Continue: 'متابعة',
  Evaluate: 'تقييم',
  'View last': 'عرض الأخير',
  'No role template': 'لا يوجد قالب دور',
  'No designation': 'بدون مسمى وظيفي',
  'Recent cycles': 'أحدث الدورات',
  'View all': 'عرض الكل',
  'No cycles yet.': 'لا توجد دورات بعد.',
  "This year's distribution": 'توزيع هذا العام',
  '{0} of {1} submitted': '{0} من {1} معتمد',
  'No employee record': 'لا يوجد سجل موظف',
  'Your user is not linked to an active Employee, so there is no team to evaluate.':
    'مستخدمك غير مرتبط بسجل موظف نشط، لذلك لا يوجد فريق لتقييمه.',
  'No one reports to you yet': 'لا يوجد موظفون يتبعون لك',
  'Ask HR to set “Reports To” on your team members’ employee records.':
    'اطلب من الموارد البشرية تعيين حقل "يتبع إلى" في سجلات موظفي فريقك.',
  // wizard
  'Evaluation period': 'فترة التقييم',
  Q1: 'الربع الأول',
  Q2: 'الربع الثاني',
  Q3: 'الربع الثالث',
  Q4: 'الربع الرابع',
  H1: 'النصف الأول',
  H2: 'النصف الثاني',
  'Full Year': 'السنة كاملة',
  Quarters: 'ربع سنوي',
  Halves: 'نصف سنوي',
  Year: 'سنوي',
  'Pick dates': 'حدد التواريخ',
  'This period has not ended yet.': 'هذه الفترة لم تنتهِ بعد.',
  'Who are you evaluating?': 'من ستقيّم؟',
  Review: 'المراجعة',
  'Last 3 Months': 'آخر 3 أشهر',
  'Last 6 Months': 'آخر 6 أشهر',
  'Last 12 Months': 'آخر 12 شهراً',
  Custom: 'مخصص',
  'From date': 'من تاريخ',
  'To date': 'إلى تاريخ',
  'Cycle name': 'اسم الدورة',
  Next: 'التالي',
  'Select all': 'تحديد الكل',
  Clear: 'مسح',
  'Role template': 'قالب الدور',
  'Choose template': 'اختر القالب',
  'Has an open draft': 'لديه مسودة مفتوحة',
  'Start evaluation': 'بدء التقييم',
  '{0} employees selected': 'تم اختيار {0} موظف',
  'Choose a role template for every selected employee.': 'اختر قالب الدور لكل موظف محدد.',
  'Select at least one employee.': 'اختر موظفاً واحداً على الأقل.',
  '{0} evaluation(s) created': 'تم إنشاء {0} تقييم',
  'Some employees were skipped': 'تم تخطي بعض الموظفين',
  'Each evaluation uses the role template plus the general behavioral factors.':
    'كل تقييم يستخدم قالب الدور بالإضافة إلى العوامل السلوكية العامة.',
  // evaluate
  'Role criteria': 'معايير الدور',
  'General factors / behavioral': 'العوامل العامة / السلوكية',
  Behavioral: 'السلوكيات',
  Weight: 'الوزن',
  'What to evaluate': 'ما يتم تقييمه',
  'Evidence / comment': 'الأدلة / التعليق',
  'Evidence is required for ratings of 1–2': 'الأدلة إلزامية للتقييم 1–2',
  'Add evidence or a comment…': 'أضف دليلاً أو تعليقاً…',
  'N/A': 'لا ينطبق',
  'No evidence for this period': 'لا توجد أدلة لهذه الفترة',
  'Not rated yet': 'لم يُقيَّم بعد',
  '{0} of {1} rated': 'تم تقييم {0} من {1}',
  Overall: 'الكلي',
  Percentage: 'النسبة',
  Summary: 'الملخص',
  Strengths: 'نقاط القوة',
  'Pick what applies, then add your own notes.': 'اختر ما ينطبق، ثم أضف ملاحظاتك.',
  'Other strengths or details…': 'نقاط قوة أخرى أو تفاصيل…',
  'Other areas or details…': 'مجالات أخرى أو تفاصيل…',
  'Areas for improvement': 'مجالات التحسين',
  "Manager's notes (development plan)": 'ملاحظات المدير (خطة التطوير)',
  'Action plan': 'خطة العمل',
  'Low scores (1–2) are added here automatically. Agree a clear action, owner, deadline and review date.':
    'المعايير ذات الدرجات المنخفضة (1–2) تضاف هنا تلقائياً. حدّد إجراءً واضحاً ومسؤولاً وموعداً نهائياً وتاريخ مراجعة.',
  Criterion: 'المعيار',
  Evidence: 'الأدلة',
  'Action / support': 'الإجراء / الدعم',
  Owner: 'المسؤول',
  Deadline: 'الموعد النهائي',
  'Review date': 'تاريخ المراجعة',
  Status: 'الحالة',
  'In Progress': 'قيد التنفيذ',
  Done: 'منجز',
  'Add row': 'إضافة بند',
  'Submit evaluation': 'اعتماد التقييم',
  'Submit this evaluation? It will be locked and cannot be edited afterwards.':
    'هل تريد اعتماد هذا التقييم؟ سيتم قفله ولا يمكن تعديله بعد ذلك.',
  'Evaluation submitted': 'تم اعتماد التقييم',
  'Cancel evaluation': 'إلغاء التقييم',
  'Cancel this submitted evaluation?': 'هل تريد إلغاء هذا التقييم المعتمد؟',
  'Delete draft': 'حذف المسودة',
  'Delete this draft evaluation?': 'هل تريد حذف مسودة التقييم هذه؟',
  'Change template': 'تغيير القالب',
  'Change the role template? Ratings for criteria that also exist in the new template are kept.':
    'تغيير قالب الدور؟ سيتم الاحتفاظ بتقييمات المعايير الموجودة في القالب الجديد.',
  'All changes saved': 'تم حفظ كل التغييرات',
  'Unsaved changes': 'تغييرات غير محفوظة',
  'Ready to submit': 'جاهز للاعتماد',
  'Rate every criterion (or mark N/A) to submit.': 'قيّم كل معيار (أو اختر لا ينطبق) لتتمكن من الاعتماد.',
  'Add evidence for every rating of 1–2.': 'أضف الأدلة لكل تقييم 1–2.',
  'Fill in the action for every action plan row.': 'أكمل الإجراء لكل بند في خطة العمل.',
  'Previous evaluations': 'التقييمات السابقة',
  Period: 'الفترة',
  Evaluator: 'المقيِّم',
  Cycle: 'الدورة',
  Focus: 'التركيز',
  'Jump to': 'انتقل إلى',
  'Next unrated': 'التالي غير المقيَّم',
  'Rating scale': 'سلم التقييم',
  // levels / scale
  Outstanding: 'متميز',
  Strong: 'قوي',
  'Meets Expectations': 'يلبي التوقعات',
  'Needs Improvement': 'يحتاج إلى تحسين',
  Unsatisfactory: 'غير مرضٍ',
  'Consistently exceeds expectations.': 'يتجاوز التوقعات باستمرار.',
  'Regularly exceeds expectations.': 'يتجاوز التوقعات بانتظام.',
  "Meets the role's requirements consistently.": 'يلبي متطلبات الدور باستمرار.',
  'Partly meets expectations.': 'يلبي التوقعات جزئياً.',
  'Does not meet expectations.': 'لا يلبي التوقعات.',
  // lists
  'Search employee…': 'ابحث عن موظف…',
  Employee: 'الموظف',
  Score: 'الدرجة',
  Level: 'المستوى',
  'No evaluations found.': 'لا توجد تقييمات.',
  'Load more': 'تحميل المزيد',
  Department: 'القسم',
  Designation: 'المسمى الوظيفي',
  // cycles
  'No cycles found.': 'لا توجد دورات.',
  Completed: 'مكتمل',
  Progress: 'التقدم',
  'Add employees': 'إضافة موظفين',
  'Delete cycle': 'حذف الدورة',
  'Delete this cycle and its draft evaluations?': 'حذف هذه الدورة ومسودات تقييماتها؟',
  'Remove this employee from the cycle? Their draft evaluation will be deleted.':
    'إزالة هذا الموظف من الدورة؟ سيتم حذف مسودة تقييمه.',
  'Everyone in your team is already in this cycle.': 'كل أعضاء فريقك موجودون في هذه الدورة.',
  'Rename': 'إعادة تسمية',
  // analysis
  Evaluated: 'تم تقييمهم',
  'Strong or above': 'قوي فأعلى',
  'Score distribution': 'توزيع المستويات',
  'By department': 'حسب القسم',
  'Weakest criteria': 'أضعف المعايير',
  'Strongest criteria': 'أقوى المعايير',
  'Team ranking': 'ترتيب الفريق',
  'Rated 1–2': 'تقييم 1–2',
  'No submitted evaluations in this period.': 'لا توجد تقييمات معتمدة في هذه الفترة.',
  'This year': 'هذا العام',
  'Last year': 'العام الماضي',
  'All time': 'كل الفترات',
  Role: 'الدور',
  // templates & settings
  'Role templates': 'قوالب الأدوار',
  'Behavioral template': 'القالب السلوكي',
  'New template': 'قالب جديد',
  'Template name': 'اسم القالب',
  Type: 'النوع',
  Active: 'نشط',
  Inactive: 'غير نشط',
  'Applies to designations': 'ينطبق على المسميات الوظيفية',
  'Add designation…': 'أضف مسمى وظيفي…',
  Criteria: 'المعايير',
  'Add criterion': 'إضافة معيار',
  '{0} criteria': '{0} معيار',
  'Not linked to any designation': 'غير مرتبط بأي مسمى وظيفي',
  'Template saved': 'تم حفظ القالب',
  'Score weights': 'أوزان الدرجات',
  'Role criteria weight': 'وزن معايير الدور',
  'Behavioral weight': 'الوزن السلوكي',
  'Must add up to 100%.': 'يجب أن يكون المجموع 100%.',
  'Fallback role template': 'قالب الدور الافتراضي',
  'Used when a designation is not linked to any template.': 'يُستخدم عندما لا يكون المسمى الوظيفي مرتبطاً بأي قالب.',
  Rules: 'القواعد',
  'Low score threshold': 'حد الدرجة المنخفضة',
  'Ratings at or below this need evidence and an action plan row.': 'التقييمات عند هذا الحد أو أقل تتطلب أدلة وبنداً في خطة العمل.',
  'Review after (days)': 'المراجعة بعد (أيام)',
  'Managers can evaluate indirect reports': 'يمكن للمدير تقييم التابعين غير المباشرين',
  'Prevent overlapping evaluations': 'منع تداخل فترات التقييم',
  'Settings saved': 'تم حفظ الإعدادات',
  'Admins only': 'للمسؤولين فقط',
  None: 'لا شيء',
  'By role': 'حسب الدور',
  'By projects': 'حسب المشاريع',
  'Evaluate by': 'التقييم حسب',
  Projects: 'المشاريع',
  'No projects yet': 'لا توجد مشاريع بعد',
  'Add a task to this project…': 'أضف مهمة لهذا المشروع…',
  'Add project manually': 'إضافة مشروع يدوياً',
  'Add from ERPNext': 'إضافة من ERPNext',
  'Add the projects this employee worked on — from ERPNext (by sales person) or manually. Each project gets the standard project criteria.':
    'أضف المشاريع التي عمل عليها الموظف — من ERPNext (حسب مندوب المبيعات) أو يدوياً. كل مشروع يأخذ معايير المشاريع القياسية.',
  'Add the projects inside the evaluation — from ERPNext or manually.': 'تُضاف المشاريع داخل التقييم — من ERPNext أو يدوياً.',
  'Projects from submitted sales invoices between {0} and {1} where this employee is in the sales team.':
    'المشاريع من فواتير المبيعات المعتمدة بين {0} و{1} التي يكون فيها هذا الموظف ضمن فريق المبيعات.',
  'Sales person': 'مندوب المبيعات',
  'This employee is not linked to a Sales Person in ERPNext.': 'هذا الموظف غير مرتبط بمندوب مبيعات في ERPNext.',
  'No invoiced projects for this employee in the evaluation period.': 'لا توجد مشاريع مفوترة لهذا الموظف خلال فترة التقييم.',
  '{0} invoices': '{0} فواتير',
  Share: 'الحصة',
  Added: 'مضاف',
  'Add {0} project(s)': 'إضافة {0} مشروع',
  '{0} project(s) added': 'تمت إضافة {0} مشروع',
  'Project criteria template': 'قالب معايير المشاريع',
  'Criteria rated for every project in project-based evaluations.': 'المعايير التي تُقيَّم لكل مشروع في التقييم حسب المشاريع.',
  'Project name': 'اسم المشروع',
  Due: 'مستحقة',
  'Add at least one project and task.': 'أضف مشروعاً ومهمة واحدة على الأقل.',
  'Each evaluation uses the role criteria or the employee’s projects, plus the general behavioral factors.':
    'كل تقييم يستخدم معايير الدور أو مشاريع الموظف، بالإضافة إلى العوامل السلوكية العامة.',
  'Employees & Roles': 'الموظفون والأدوار',
  'Job titles, departments and managers used for evaluations only — ERPNext records are not changed.':
    'المسميات والأقسام والمدراء المستخدمة في التقييم فقط — لا يتم تعديل سجلات ERPNext.',
  'Import from Excel': 'استيراد من Excel',
  'New department': 'قسم جديد',
  'Department name': 'اسم القسم',
  'Arabic name': 'الاسم بالعربية',
  'Active employees': 'الموظفون النشطون',
  'With evaluation profile': 'لديهم ملف تقييم',
  'Without role template': 'بدون قالب دور',
  'No department': 'بدون قسم',
  Table: 'جدول',
  Structure: 'الهيكل',
  'Job title': 'المسمى الوظيفي',
  'Direct manager': 'المدير المباشر',
  'from ERPNext': 'من ERPNext',
  '{0} unsaved changes': '{0} تغييرات غير محفوظة',
  Undo: 'تراجع',
  'You have unsaved changes. Leave without saving?': 'لديك تغييرات غير محفوظة. هل تريد المغادرة دون حفظ؟',
  Leave: 'مغادرة',
  'Review the matches below. Only checked rows will be saved.': 'راجع المطابقات أدناه. سيتم حفظ الصفوف المحددة فقط.',
  'In the file': 'في الملف',
  new: 'جديد',
  'Apply {0} rows': 'تطبيق {0} صفوف',
  '{0} employees updated': 'تم تحديث {0} موظف',
  'Employee not found in ERPNext': 'الموظف غير موجود في ERPNext',
  'Employee is not active': 'الموظف غير نشط',
  'No matching role template': 'لا يوجد قالب دور مطابق',
  'Manager not found': 'المدير غير موجود',
  'Manager is not active': 'المدير غير نشط',
}

export function t(key, ...args) {
  let s = lang.value === 'ar' ? AR[key] || key : key
  args.forEach((a, i) => {
    s = s.replace(`{${i}}`, a)
  })
  return s
}

// ------------------------------------------------------------------ formatting

export function fmtDate(d) {
  if (!d) return ''
  const [y, m, day] = String(d).slice(0, 10).split('-')
  return `${day}-${m}-${y}`
}

export function fmtScore(v) {
  return v ? Number(v).toFixed(2) : '–'
}

export const LEVELS = [
  { min: 4.5, key: 'Outstanding', n: 5 },
  { min: 3.5, key: 'Strong', n: 4 },
  { min: 2.5, key: 'Meets Expectations', n: 3 },
  { min: 1.5, key: 'Needs Improvement', n: 2 },
  { min: 0.01, key: 'Unsatisfactory', n: 1 },
]

export const SCALE = {
  5: ['Outstanding', 'Consistently exceeds expectations.'],
  4: ['Strong', 'Regularly exceeds expectations.'],
  3: ['Meets Expectations', "Meets the role's requirements consistently."],
  2: ['Needs Improvement', 'Partly meets expectations.'],
  1: ['Unsatisfactory', 'Does not meet expectations.'],
}

export function levelFor(score) {
  return LEVELS.find((l) => Number(score) >= l.min) || null
}

export function levelNum(levelKey) {
  const l = LEVELS.find((x) => x.key === levelKey)
  return l ? l.n : null
}
