import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { dashboardAPI, aiAPI } from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import { Badge } from '../components/ui/badge';
import {
  Users,
  ShoppingCart,
  Receipt,
  CreditCard,
  TrendingUp,
  TrendingDown,
  DollarSign,
  AlertCircle,
  ArrowRight,
  Sparkles,
  Loader2,
} from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
} from 'recharts';
import { toast } from 'sonner';

const formatCurrency = (value) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
};

const StatCard = ({ title, value, icon: Icon, trend, trendValue, color = 'primary' }) => (
  <Card className="card-hover" data-testid={`stat-card-${title.toLowerCase().replace(/\s+/g, '-')}`}>
    <CardContent className="p-6">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-muted-foreground">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
          {trend && (
            <div className={`flex items-center gap-1 mt-2 text-xs ${trend === 'up' ? 'text-emerald-600' : 'text-red-600'}`}>
              {trend === 'up' ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
              <span>{trendValue}</span>
            </div>
          )}
        </div>
        <div className={`p-3 rounded-lg ${color === 'primary' ? 'bg-primary/10' : `bg-${color}-100`}`}>
          <Icon className={`h-6 w-6 ${color === 'primary' ? 'text-primary' : `text-${color}-600`}`} />
        </div>
      </div>
    </CardContent>
  </Card>
);

const RecentItem = ({ type, data }) => {
  const getStatusClass = (status) => {
    const statusMap = {
      draft: 'status-draft',
      confirmed: 'status-confirmed',
      sent: 'status-sent',
      paid: 'status-paid',
      delivered: 'status-delivered',
      posted: 'status-posted',
      overdue: 'status-overdue',
      cancelled: 'status-cancelled',
    };
    return statusMap[status] || 'status-draft';
  };

  return (
    <div className="flex items-center justify-between py-3 border-b border-slate-100 last:border-0">
      <div>
        <p className="font-medium text-sm">{data.order_number || data.invoice_number || data.payment_number}</p>
        <p className="text-xs text-muted-foreground">{data.customer_name}</p>
      </div>
      <div className="text-right">
        <p className="font-medium text-sm">{formatCurrency(data.grand_total || data.amount)}</p>
        {data.status && (
          <Badge variant="secondary" className={`status-badge ${getStatusClass(data.status)}`}>
            {data.status}
          </Badge>
        )}
        {data.payment_method && (
          <Badge variant="secondary" className="status-badge status-paid">
            {data.payment_method.replace('_', ' ')}
          </Badge>
        )}
      </div>
    </div>
  );
};

export const Dashboard = () => {
  const [loading, setLoading] = useState(true);
  const [summary, setSummary] = useState(null);
  const [recentActivity, setRecentActivity] = useState(null);
  const [trends, setTrends] = useState(null);
  const [aiSuggestions, setAiSuggestions] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [summaryRes, activityRes, trendsRes] = await Promise.all([
          dashboardAPI.summary(),
          dashboardAPI.recentActivity(),
          dashboardAPI.monthlyTrends(),
        ]);
        setSummary(summaryRes.data);
        setRecentActivity(activityRes.data);
        setTrends(trendsRes.data.trends);
      } catch (error) {
        toast.error('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const fetchAiSuggestions = async () => {
    setAiLoading(true);
    try {
      const response = await aiAPI.suggestions();
      setAiSuggestions(response.data.suggestions);
    } catch (error) {
      toast.error('Failed to get AI suggestions');
    } finally {
      setAiLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[1, 2, 3, 4].map((i) => (
            <Card key={i}>
              <CardContent className="p-6">
                <Skeleton className="h-4 w-24 mb-2" />
                <Skeleton className="h-8 w-32" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="dashboard-container">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Customers"
          value={summary?.customers?.total || 0}
          icon={Users}
        />
        <StatCard
          title="Sales Orders"
          value={formatCurrency(summary?.sales_orders?.value || 0)}
          icon={ShoppingCart}
          trend="up"
          trendValue={`${summary?.sales_orders?.pending || 0} pending`}
        />
        <StatCard
          title="Outstanding AR"
          value={formatCurrency(summary?.invoices?.outstanding || 0)}
          icon={Receipt}
          trend={summary?.invoices?.overdue > 0 ? 'down' : 'up'}
          trendValue={`${summary?.invoices?.overdue || 0} overdue`}
        />
        <StatCard
          title="Payments This Month"
          value={formatCurrency(summary?.payments?.this_month || 0)}
          icon={CreditCard}
        />
      </div>

      {/* Financial Summary */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2 card-hover" data-testid="revenue-chart">
          <CardHeader>
            <CardTitle className="text-lg">Revenue Trend</CardTitle>
            <CardDescription>Monthly sales and payments over the last 6 months</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={trends}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="month" tick={{ fontSize: 12 }} stroke="#64748B" />
                  <YAxis tick={{ fontSize: 12 }} stroke="#64748B" tickFormatter={(v) => `$${v / 1000}k`} />
                  <Tooltip
                    formatter={(value) => formatCurrency(value)}
                    contentStyle={{ borderRadius: '8px', border: '1px solid #E2E8F0' }}
                  />
                  <Line
                    type="monotone"
                    dataKey="sales"
                    stroke="#10B981"
                    strokeWidth={2}
                    dot={{ fill: '#10B981' }}
                    name="Sales"
                  />
                  <Line
                    type="monotone"
                    dataKey="payments"
                    stroke="#3B82F6"
                    strokeWidth={2}
                    dot={{ fill: '#3B82F6' }}
                    name="Payments"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card className="card-hover" data-testid="financial-summary">
          <CardHeader>
            <CardTitle className="text-lg">Financial Summary</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between py-2 border-b">
              <span className="text-sm text-muted-foreground">Total Assets</span>
              <span className="font-semibold">{formatCurrency(summary?.financials?.total_assets || 0)}</span>
            </div>
            <div className="flex items-center justify-between py-2 border-b">
              <span className="text-sm text-muted-foreground">Total Liabilities</span>
              <span className="font-semibold">{formatCurrency(summary?.financials?.total_liabilities || 0)}</span>
            </div>
            <div className="flex items-center justify-between py-2 border-b">
              <span className="text-sm text-muted-foreground">Total Equity</span>
              <span className="font-semibold">{formatCurrency(summary?.financials?.total_equity || 0)}</span>
            </div>
            <div className="flex items-center justify-between py-2 border-b">
              <span className="text-sm text-muted-foreground">Total Revenue</span>
              <span className="font-semibold text-emerald-600">{formatCurrency(summary?.financials?.total_revenue || 0)}</span>
            </div>
            <div className="flex items-center justify-between py-2 border-b">
              <span className="text-sm text-muted-foreground">Total Expenses</span>
              <span className="font-semibold text-red-600">{formatCurrency(summary?.financials?.total_expenses || 0)}</span>
            </div>
            <div className="flex items-center justify-between py-2 bg-slate-50 px-3 rounded-lg">
              <span className="font-medium">Net Income</span>
              <span className={`font-bold text-lg ${(summary?.financials?.net_income || 0) >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                {formatCurrency(summary?.financials?.net_income || 0)}
              </span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity & AI Insights */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Orders */}
        <Card className="card-hover" data-testid="recent-orders">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-lg">Recent Orders</CardTitle>
            <Link to="/sales-orders">
              <Button variant="ghost" size="sm">
                View All <ArrowRight className="ml-1 h-4 w-4" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent>
            {recentActivity?.recent_orders?.length > 0 ? (
              recentActivity.recent_orders.map((order) => (
                <RecentItem key={order.id} type="order" data={order} />
              ))
            ) : (
              <p className="text-sm text-muted-foreground text-center py-4">No recent orders</p>
            )}
          </CardContent>
        </Card>

        {/* Recent Invoices */}
        <Card className="card-hover" data-testid="recent-invoices">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-lg">Recent Invoices</CardTitle>
            <Link to="/invoices">
              <Button variant="ghost" size="sm">
                View All <ArrowRight className="ml-1 h-4 w-4" />
              </Button>
            </Link>
          </CardHeader>
          <CardContent>
            {recentActivity?.recent_invoices?.length > 0 ? (
              recentActivity.recent_invoices.map((invoice) => (
                <RecentItem key={invoice.id} type="invoice" data={invoice} />
              ))
            ) : (
              <p className="text-sm text-muted-foreground text-center py-4">No recent invoices</p>
            )}
          </CardContent>
        </Card>

        {/* AI Insights */}
        <Card className="card-hover bg-gradient-to-br from-primary/5 to-emerald-500/5" data-testid="ai-insights">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-emerald-500" />
              AI Insights
            </CardTitle>
            <CardDescription>Get AI-powered suggestions for your business</CardDescription>
          </CardHeader>
          <CardContent>
            {aiSuggestions ? (
              <div className="prose prose-sm max-w-none">
                <p className="text-sm whitespace-pre-wrap">{aiSuggestions}</p>
              </div>
            ) : (
              <div className="text-center py-4">
                <p className="text-sm text-muted-foreground mb-4">
                  Click below to get AI-powered business suggestions based on your data.
                </p>
                <Button onClick={fetchAiSuggestions} disabled={aiLoading} data-testid="get-ai-suggestions-btn">
                  {aiLoading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Analyzing...
                    </>
                  ) : (
                    <>
                      <Sparkles className="mr-2 h-4 w-4" />
                      Get Suggestions
                    </>
                  )}
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card data-testid="quick-actions">
        <CardHeader>
          <CardTitle className="text-lg">Quick Actions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <Link to="/customers">
              <Button variant="outline" className="w-full h-auto py-4 flex flex-col gap-2" data-testid="quick-action-customers">
                <Users className="h-5 w-5" />
                <span>New Customer</span>
              </Button>
            </Link>
            <Link to="/sales-orders">
              <Button variant="outline" className="w-full h-auto py-4 flex flex-col gap-2" data-testid="quick-action-order">
                <ShoppingCart className="h-5 w-5" />
                <span>New Order</span>
              </Button>
            </Link>
            <Link to="/invoices">
              <Button variant="outline" className="w-full h-auto py-4 flex flex-col gap-2" data-testid="quick-action-invoice">
                <Receipt className="h-5 w-5" />
                <span>New Invoice</span>
              </Button>
            </Link>
            <Link to="/journals">
              <Button variant="outline" className="w-full h-auto py-4 flex flex-col gap-2" data-testid="quick-action-journal">
                <DollarSign className="h-5 w-5" />
                <span>Journal Entry</span>
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
