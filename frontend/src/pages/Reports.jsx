import React, { useState, useEffect } from 'react';
import { reportsAPI } from '../lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { Badge } from '../components/ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';
import { toast } from 'sonner';

const formatCurrency = (value) =>
  new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);

export const BalanceSheet = () => {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const response = await reportsAPI.balanceSheet();
        setReport(response.data);
      } catch (error) {
        toast.error('Failed to load balance sheet');
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    );
  }

  const AccountSection = ({ title, accounts, total, color }) => (
    <div className="space-y-2">
      <h3 className={`font-semibold text-lg ${color}`}>{title}</h3>
      <div className="border rounded-lg overflow-hidden">
        <Table>
          <TableHeader>
            <TableRow className="bg-slate-50">
              <TableHead className="w-24">Code</TableHead>
              <TableHead>Account</TableHead>
              <TableHead className="text-right">Balance</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {accounts.map((account, i) => (
              <TableRow key={i}>
                <TableCell className="font-mono">{account.code}</TableCell>
                <TableCell>{account.name}</TableCell>
                <TableCell className="text-right font-medium">{formatCurrency(account.balance)}</TableCell>
              </TableRow>
            ))}
            <TableRow className="bg-slate-50 font-semibold">
              <TableCell colSpan={2}>Total {title}</TableCell>
              <TableCell className="text-right">{formatCurrency(total)}</TableCell>
            </TableRow>
          </TableBody>
        </Table>
      </div>
    </div>
  );

  return (
    <div className="space-y-6" data-testid="balance-sheet-page">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Balance Sheet</h2>
          <p className="text-muted-foreground">As of {new Date(report.as_of_date).toLocaleDateString()}</p>
        </div>
        <Badge variant={report.is_balanced ? 'default' : 'destructive'} className={report.is_balanced ? 'bg-emerald-100 text-emerald-700' : ''}>
          {report.is_balanced ? 'Balanced' : 'Out of Balance'}
        </Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-blue-600">Assets</CardTitle>
          </CardHeader>
          <CardContent>
            <AccountSection
              title="Assets"
              accounts={report.assets.accounts}
              total={report.assets.total}
              color="text-blue-600"
            />
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-orange-600">Liabilities</CardTitle>
            </CardHeader>
            <CardContent>
              <AccountSection
                title="Liabilities"
                accounts={report.liabilities.accounts}
                total={report.liabilities.total}
                color="text-orange-600"
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-purple-600">Equity</CardTitle>
            </CardHeader>
            <CardContent>
              <AccountSection
                title="Equity"
                accounts={report.equity.accounts}
                total={report.equity.total}
                color="text-purple-600"
              />
            </CardContent>
          </Card>
        </div>
      </div>

      <Card>
        <CardContent className="pt-6">
          <div className="flex justify-between items-center py-4 border-t">
            <span className="text-lg font-semibold">Total Assets</span>
            <span className="text-lg font-bold text-blue-600">{formatCurrency(report.assets.total)}</span>
          </div>
          <div className="flex justify-between items-center py-4 border-t">
            <span className="text-lg font-semibold">Total Liabilities + Equity</span>
            <span className="text-lg font-bold text-orange-600">{formatCurrency(report.total_liabilities_and_equity)}</span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export const IncomeStatement = () => {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const response = await reportsAPI.incomeStatement();
        setReport(response.data);
      } catch (error) {
        toast.error('Failed to load income statement');
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    );
  }

  return (
    <div className="space-y-6" data-testid="income-statement-page">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Income Statement</h2>
        <p className="text-muted-foreground">
          {new Date(report.period.start).toLocaleDateString()} - {new Date(report.period.end).toLocaleDateString()}
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-emerald-600">Revenue</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="border rounded-lg overflow-hidden">
              <Table>
                <TableHeader>
                  <TableRow className="bg-slate-50">
                    <TableHead className="w-24">Code</TableHead>
                    <TableHead>Account</TableHead>
                    <TableHead className="text-right">Amount</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {report.revenue.accounts.map((account, i) => (
                    <TableRow key={i}>
                      <TableCell className="font-mono">{account.code}</TableCell>
                      <TableCell>{account.name}</TableCell>
                      <TableCell className="text-right font-medium text-emerald-600">
                        {formatCurrency(account.balance)}
                      </TableCell>
                    </TableRow>
                  ))}
                  <TableRow className="bg-emerald-50 font-semibold">
                    <TableCell colSpan={2}>Total Revenue</TableCell>
                    <TableCell className="text-right text-emerald-600">{formatCurrency(report.revenue.total)}</TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-red-600">Expenses</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="border rounded-lg overflow-hidden">
              <Table>
                <TableHeader>
                  <TableRow className="bg-slate-50">
                    <TableHead className="w-24">Code</TableHead>
                    <TableHead>Account</TableHead>
                    <TableHead className="text-right">Amount</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {report.expenses.accounts.map((account, i) => (
                    <TableRow key={i}>
                      <TableCell className="font-mono">{account.code}</TableCell>
                      <TableCell>{account.name}</TableCell>
                      <TableCell className="text-right font-medium text-red-600">
                        {formatCurrency(account.balance)}
                      </TableCell>
                    </TableRow>
                  ))}
                  <TableRow className="bg-red-50 font-semibold">
                    <TableCell colSpan={2}>Total Expenses</TableCell>
                    <TableCell className="text-right text-red-600">{formatCurrency(report.expenses.total)}</TableCell>
                  </TableRow>
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card className={report.net_income >= 0 ? 'border-emerald-200' : 'border-red-200'}>
        <CardContent className="pt-6">
          <div className="flex justify-between items-center py-4">
            <span className="text-xl font-semibold">Net Income</span>
            <span className={`text-2xl font-bold ${report.net_income >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
              {formatCurrency(report.net_income)}
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export const ARAgingReport = () => {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchReport = async () => {
      try {
        const response = await reportsAPI.arAging();
        setReport(response.data);
      } catch (error) {
        toast.error('Failed to load AR aging report');
      } finally {
        setLoading(false);
      }
    };
    fetchReport();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-64" />
        <Skeleton className="h-96 w-full" />
      </div>
    );
  }

  const AgingBucket = ({ title, invoices, total, color }) => (
    <Card className={`border-l-4 ${color}`}>
      <CardHeader className="pb-2">
        <CardTitle className="text-base">{title}</CardTitle>
        <p className="text-2xl font-bold">{formatCurrency(total)}</p>
      </CardHeader>
      <CardContent>
        {invoices.length === 0 ? (
          <p className="text-sm text-muted-foreground">No invoices</p>
        ) : (
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {invoices.map((inv, i) => (
              <div key={i} className="flex justify-between text-sm">
                <span>{inv.invoice_number}</span>
                <span className="font-medium">{formatCurrency(inv.balance_due)}</span>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );

  return (
    <div className="space-y-6" data-testid="ar-aging-page">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Accounts Receivable Aging</h2>
        <p className="text-muted-foreground">Outstanding invoice balances by age</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <AgingBucket
          title="Current"
          invoices={report.aging.current}
          total={report.totals.current}
          color="border-l-emerald-500"
        />
        <AgingBucket
          title="1-30 Days"
          invoices={report.aging['1_30_days']}
          total={report.totals['1_30_days']}
          color="border-l-yellow-500"
        />
        <AgingBucket
          title="31-60 Days"
          invoices={report.aging['31_60_days']}
          total={report.totals['31_60_days']}
          color="border-l-orange-500"
        />
        <AgingBucket
          title="61-90 Days"
          invoices={report.aging['61_90_days']}
          total={report.totals['61_90_days']}
          color="border-l-red-400"
        />
        <AgingBucket
          title="Over 90 Days"
          invoices={report.aging.over_90_days}
          total={report.totals.over_90_days}
          color="border-l-red-600"
        />
      </div>

      <Card>
        <CardContent className="pt-6">
          <div className="flex justify-between items-center">
            <span className="text-lg font-semibold">Total Outstanding</span>
            <span className="text-2xl font-bold">
              {formatCurrency(
                report.totals.current +
                  report.totals['1_30_days'] +
                  report.totals['31_60_days'] +
                  report.totals['61_90_days'] +
                  report.totals.over_90_days
              )}
            </span>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};
