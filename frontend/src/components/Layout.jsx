import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import {
  LayoutDashboard,
  Building2,
  Users,
  BookOpen,
  FileText,
  ShoppingCart,
  Receipt,
  CreditCard,
  BarChart3,
  Settings,
  LogOut,
  ChevronDown,
  Menu,
  X,
  Sparkles,
  History,
  GitBranch,
  Shield,
  Calendar,
} from 'lucide-react';
import { Button } from './ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';
import { Avatar, AvatarFallback } from './ui/avatar';
import { ScrollArea } from './ui/scroll-area';
import { Toaster } from './ui/sonner';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  {
    name: 'Core',
    icon: Building2,
    children: [
      { name: 'Company', href: '/company', icon: Building2 },
      { name: 'Branches', href: '/branches', icon: GitBranch },
      { name: 'Users', href: '/users', icon: Users },
      { name: 'Roles', href: '/roles', icon: Shield },
      { name: 'Fiscal Years', href: '/fiscal-years', icon: Calendar },
    ],
  },
  {
    name: 'Accounting',
    icon: BookOpen,
    children: [
      { name: 'Chart of Accounts', href: '/accounts', icon: BookOpen },
      { name: 'Journal Entries', href: '/journals', icon: FileText },
      { name: 'General Ledger', href: '/reports/ledger', icon: FileText },
    ],
  },
  {
    name: 'Sales',
    icon: ShoppingCart,
    children: [
      { name: 'Customers', href: '/customers', icon: Users },
      { name: 'Sales Orders', href: '/sales-orders', icon: ShoppingCart },
      { name: 'Invoices', href: '/invoices', icon: Receipt },
      { name: 'Payments', href: '/payments', icon: CreditCard },
    ],
  },
  {
    name: 'Reports',
    icon: BarChart3,
    children: [
      { name: 'Balance Sheet', href: '/reports/balance-sheet', icon: FileText },
      { name: 'Income Statement', href: '/reports/income-statement', icon: FileText },
      { name: 'AR Aging', href: '/reports/ar-aging', icon: FileText },
    ],
  },
  { name: 'AI Insights', href: '/ai-insights', icon: Sparkles },
  { name: 'Audit Logs', href: '/audit-logs', icon: History },
  { name: 'Settings', href: '/settings', icon: Settings },
];

export const Layout = ({ children }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [expandedSections, setExpandedSections] = useState(['Core', 'Accounting', 'Sales', 'Reports']);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const toggleSection = (name) => {
    setExpandedSections((prev) =>
      prev.includes(name) ? prev.filter((s) => s !== name) : [...prev, name]
    );
  };

  const isActive = (href) => location.pathname === href;

  const NavItem = ({ item, depth = 0 }) => {
    const hasChildren = item.children && item.children.length > 0;
    const isExpanded = expandedSections.includes(item.name);
    const Icon = item.icon;

    if (hasChildren) {
      return (
        <div>
          <button
            onClick={() => toggleSection(item.name)}
            className="w-full sidebar-item justify-between"
            data-testid={`nav-section-${item.name.toLowerCase().replace(/\s+/g, '-')}`}
          >
            <span className="flex items-center gap-3">
              <Icon className="h-4 w-4" />
              {item.name}
            </span>
            <ChevronDown
              className={`h-4 w-4 transition-transform ${isExpanded ? 'rotate-180' : ''}`}
            />
          </button>
          {isExpanded && (
            <div className="ml-4 mt-1 space-y-1">
              {item.children.map((child) => (
                <NavItem key={child.href} item={child} depth={depth + 1} />
              ))}
            </div>
          )}
        </div>
      );
    }

    return (
      <Link
        to={item.href}
        className={`sidebar-item ${isActive(item.href) ? 'active' : ''}`}
        onClick={() => setSidebarOpen(false)}
        data-testid={`nav-${item.name.toLowerCase().replace(/\s+/g, '-')}`}
      >
        <Icon className="h-4 w-4" />
        {item.name}
      </Link>
    );
  };

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Mobile sidebar backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`sidebar fixed inset-y-0 left-0 z-50 w-64 transform transition-transform duration-300 lg:relative lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-16 items-center justify-between px-4 border-b border-white/10">
          <Link to="/dashboard" className="flex items-center gap-2" data-testid="logo-link">
            <div className="h-8 w-8 rounded-md bg-emerald-500 flex items-center justify-center">
              <span className="text-white font-bold text-sm">E1</span>
            </div>
            <span className="font-bold text-lg">Enterprise ERP</span>
          </Link>
          <button
            className="lg:hidden text-white/70 hover:text-white"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <ScrollArea className="h-[calc(100vh-4rem)] py-4">
          <nav className="space-y-1 px-3">
            {navigation.map((item) => (
              <NavItem key={item.name} item={item} />
            ))}
          </nav>
        </ScrollArea>
      </aside>

      {/* Main content */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Header */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b bg-white px-4 shadow-sm">
          <div className="flex items-center gap-4">
            <button
              className="lg:hidden"
              onClick={() => setSidebarOpen(true)}
              data-testid="mobile-menu-btn"
            >
              <Menu className="h-6 w-6" />
            </button>
            <h1 className="text-lg font-semibold text-slate-900">
              {navigation.find((n) => n.href === location.pathname)?.name ||
                navigation
                  .flatMap((n) => n.children || [])
                  .find((c) => c.href === location.pathname)?.name ||
                'Dashboard'}
            </h1>
          </div>

          <div className="flex items-center gap-4">
            <span className="text-sm text-slate-500 hidden sm:block">
              {user?.company_name}
            </span>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="ghost" className="flex items-center gap-2" data-testid="user-menu-btn">
                  <Avatar className="h-8 w-8">
                    <AvatarFallback className="bg-primary text-primary-foreground">
                      {user?.first_name?.[0]}
                      {user?.last_name?.[0]}
                    </AvatarFallback>
                  </Avatar>
                  <span className="hidden sm:block text-sm font-medium">
                    {user?.first_name} {user?.last_name}
                  </span>
                  <ChevronDown className="h-4 w-4" />
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="w-56">
                <div className="px-2 py-1.5">
                  <p className="text-sm font-medium">{user?.email}</p>
                  <p className="text-xs text-muted-foreground">{user?.role_name}</p>
                </div>
                <DropdownMenuSeparator />
                <DropdownMenuItem asChild>
                  <Link to="/settings" data-testid="settings-link">
                    <Settings className="mr-2 h-4 w-4" />
                    Settings
                  </Link>
                </DropdownMenuItem>
                <DropdownMenuSeparator />
                <DropdownMenuItem onClick={handleLogout} className="text-red-600" data-testid="logout-btn">
                  <LogOut className="mr-2 h-4 w-4" />
                  Logout
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto bg-slate-50 p-6">
          <div className="mx-auto max-w-[1600px] animate-fade-in">{children}</div>
        </main>
      </div>

      <Toaster position="top-right" />
    </div>
  );
};
