import React, { useState } from 'react';
import { aiAPI } from '../lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { toast } from 'sonner';
import { Sparkles, Loader2, Send, Lightbulb, TrendingUp, AlertCircle } from 'lucide-react';

export const AIInsights = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [suggestionsLoading, setSuggestionsLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [suggestions, setSuggestions] = useState(null);

  const handleAnalyze = async () => {
    if (!query.trim()) {
      toast.error('Please enter a question');
      return;
    }

    setLoading(true);
    try {
      const res = await aiAPI.analyze(query);
      setResponse(res.data);
    } catch (error) {
      toast.error('Failed to get AI analysis');
    } finally {
      setLoading(false);
    }
  };

  const handleGetSuggestions = async () => {
    setSuggestionsLoading(true);
    try {
      const res = await aiAPI.suggestions();
      setSuggestions(res.data.suggestions);
    } catch (error) {
      toast.error('Failed to get AI suggestions');
    } finally {
      setSuggestionsLoading(false);
    }
  };

  const exampleQuestions = [
    "What's our current cash flow situation?",
    "Which customers have overdue payments?",
    "How can we improve our profit margins?",
    "What are the trends in our sales data?",
    "Identify potential risks in our finances",
  ];

  return (
    <div className="space-y-6" data-testid="ai-insights-page">
      <div>
        <h2 className="text-2xl font-bold tracking-tight flex items-center gap-2">
          <Sparkles className="h-6 w-6 text-emerald-500" />
          AI Insights
        </h2>
        <p className="text-muted-foreground">Ask questions about your business data and get AI-powered insights</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {/* Query Input */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Ask a Question</CardTitle>
              <CardDescription>
                Ask anything about your sales, invoices, payments, or financial data
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <Textarea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., What are our top-selling products this month?"
                rows={3}
                className="resize-none"
                data-testid="ai-query-input"
              />
              <div className="flex flex-wrap gap-2">
                {exampleQuestions.map((q, i) => (
                  <Button
                    key={i}
                    variant="outline"
                    size="sm"
                    onClick={() => setQuery(q)}
                    className="text-xs"
                  >
                    {q}
                  </Button>
                ))}
              </div>
              <Button onClick={handleAnalyze} disabled={loading} className="w-full" data-testid="ai-analyze-btn">
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Send className="mr-2 h-4 w-4" />
                    Get Insights
                  </>
                )}
              </Button>
            </CardContent>
          </Card>

          {/* Response */}
          {response && (
            <Card className="border-emerald-200 bg-emerald-50/50">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Lightbulb className="h-5 w-5 text-emerald-600" />
                  AI Response
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="prose prose-sm max-w-none">
                  <p className="whitespace-pre-wrap">{response.insight}</p>
                </div>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-6">
          {/* Quick Suggestions */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg flex items-center gap-2">
                <TrendingUp className="h-5 w-5 text-blue-500" />
                Business Suggestions
              </CardTitle>
              <CardDescription>
                Get AI-powered recommendations based on your data
              </CardDescription>
            </CardHeader>
            <CardContent>
              {suggestions ? (
                <div className="prose prose-sm max-w-none">
                  <p className="whitespace-pre-wrap text-sm">{suggestions}</p>
                </div>
              ) : (
                <Button onClick={handleGetSuggestions} disabled={suggestionsLoading} className="w-full" data-testid="ai-suggestions-btn">
                  {suggestionsLoading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Loading...
                    </>
                  ) : (
                    <>
                      <Sparkles className="mr-2 h-4 w-4" />
                      Get Suggestions
                    </>
                  )}
                </Button>
              )}
            </CardContent>
          </Card>

          {/* Info Card */}
          <Card className="bg-blue-50 border-blue-200">
            <CardContent className="pt-6">
              <div className="flex gap-3">
                <AlertCircle className="h-5 w-5 text-blue-500 flex-shrink-0 mt-0.5" />
                <div className="text-sm text-blue-800">
                  <p className="font-medium mb-1">How it works</p>
                  <p className="text-blue-600">
                    Our AI analyzes your business data including customers, orders, invoices, payments, and financial records to provide actionable insights.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
