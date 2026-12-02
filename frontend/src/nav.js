import { Users, ClipboardList, CalendarRange, BarChart3, LayoutTemplate, Settings, Network } from 'lucide-vue-next'

export const NAV = [
  { to: '/evaluation', label: 'My Team', icon: Users, exact: true },
  { to: '/evaluation/list', label: 'All Evaluations', icon: ClipboardList },
  { to: '/evaluation/cycles', label: 'Cycles', icon: CalendarRange },
  { to: '/evaluation/analysis', label: 'Analysis', icon: BarChart3 },
  { to: '/evaluation/people', label: 'Employees & Roles', icon: Network, admin: true },
  { to: '/evaluation/templates', label: 'Templates', icon: LayoutTemplate, admin: true },
  { to: '/evaluation/settings', label: 'Settings', icon: Settings, admin: true },
]
