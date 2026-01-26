import React, { useState, useEffect } from 'react';
import { auditAPI } from '../lib/api';
import { Card, CardContent } from '../components/ui/card';
import { Input } from '../components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';
import { Badge } from '../components/ui/badge';
import { Skeleton } from '../components/ui/skeleton';
import { toast } from 'sonner';
import { Search } from 'lucide-react';

const formatDateTime = (date) =>
  new Date(date).toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

const actionColors = {
  create: 'bg-emerald-100 text-emerald-700',
  update: 'bg-blue-100 text-blue-700',
  delete: 'bg-red-100 text-red-700',
  post: 'bg-purple-100 text-purple-700',
  send: 'bg-orange-100 text-orange-700',
  ai_query: 'bg-pink-100 text-pink-700',
};

export const AuditLogs = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    module: '',
    entity_type: '',
  });

  const fetchLogs = async () => {
    try {
      const params = {};
      if (filters.module) params.module = filters.module;
      if (filters.entity_type) params.entity_type = filters.entity_type;
      
      const response = await auditAPI.list(params);
      setLogs(response.data);
    } catch (error) {
      toast.error('Failed to load audit logs');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [filters]);

  return (
    <div className="space-y-6" data-testid="audit-logs-page">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Audit Logs</h2>
        <p className="text-muted-foreground">Track all system activities and changes</p>
      </div>

      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-wrap gap-4 mb-6">
            <Select
              value={filters.module}
              onValueChange={(value) => setFilters({ ...filters, module: value })}
            >
              <SelectTrigger className="w-40" data-testid="audit-module-filter">
                <SelectValue placeholder="All Modules" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="">All Modules</SelectItem>
                <SelectItem value="core">Core</SelectItem>
                <SelectItem value="accounting">Accounting</SelectItem>
                <SelectItem value="sales">Sales</SelectItem>
                <SelectItem value="ai">AI</SelectItem>
              </SelectContent>
            </Select>

            <Select
              value={filters.entity_type}
              onValueChange={(value) => setFilters({ ...filters, entity_type: value })}
            >
              <SelectTrigger className="w-40" data-testid="audit-entity-filter">
                <SelectValue placeholder="All Entities" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="">All Entities</SelectItem>
                <SelectItem value="company">Company</SelectItem>
                <SelectItem value="user">User</SelectItem>
                <SelectItem value="account">Account</SelectItem>
                <SelectItem value="journal_entry">Journal Entry</SelectItem>
                <SelectItem value="customer">Customer</SelectItem>
                <SelectItem value="sales_order">Sales Order</SelectItem>
                <SelectItem value="invoice">Invoice</SelectItem>
                <SelectItem value="payment">Payment</SelectItem>
              </SelectContent>
            </Select>
          </div>

          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map((i) => (
                <Skeleton key={i} className="h-12 w-full" />
              ))}
            </div>
          ) : (
            <div className="rounded-md border">
              <Table className="erp-table">
                <TableHeader>
                  <TableRow>
                    <TableHead>Timestamp</TableHead>
                    <TableHead>User</TableHead>
                    <TableHead>Action</TableHead>
                    <TableHead>Module</TableHead>
                    <TableHead>Entity</TableHead>
                    <TableHead>Entity ID</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {logs.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={6} className="text-center py-8 text-muted-foreground">
                        No audit logs found
                      </TableCell>
                    </TableRow>
                  ) : (
                    logs.map((log) => (
                      <TableRow key={log.id} data-testid={`audit-row-${log.id}`}>
                        <TableCell className="text-sm">{formatDateTime(log.timestamp)}</TableCell>
                        <TableCell>{log.user_email}</TableCell>
                        <TableCell>
                          <Badge className={actionColors[log.action] || 'bg-slate-100 text-slate-700'}>
                            {log.action}
                          </Badge>
                        </TableCell>
                        <TableCell className="capitalize">{log.module}</TableCell>
                        <TableCell className="capitalize">{log.entity_type.replace('_', ' ')}</TableCell>
                        <TableCell className="font-mono text-xs text-muted-foreground">
                          {log.entity_id.substring(0, 8)}...
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};
