/**
 * Workflow Progress Component
 *
 * Displays detailed progress information for orchestrator workflows
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  CheckCircle,
  XCircle,
  Clock,
  RefreshCw,
  ChevronDown,
  ChevronRight,
  AlertTriangle,
  Info
} from 'lucide-react';

interface WorkflowStep {
  step_id: string;
  name: string;
  description: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  started_at?: string;
  completed_at?: string;
  duration_seconds?: number;
  error_message?: string;
  output_data?: any;
}

interface WorkflowProgressProps {
  workflowId: string;
}

export const WorkflowProgress: React.FC<WorkflowProgressProps> = ({
  workflowId
}) => {
  const [steps, setSteps] = useState<WorkflowStep[]>([]);
  const [expandedSteps, setExpandedSteps] = useState<Set<string>>(new Set());
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (workflowId) {
      loadWorkflowSteps();

      // Set up polling for step updates
      const interval = setInterval(loadWorkflowSteps, 3000);
      return () => clearInterval(interval);
    }
  }, [workflowId]);

  const loadWorkflowSteps = async () => {
    if (!workflowId) return;

    setIsLoading(true);
    try {
      const response = await fetch(`/api/orchestrator/workflows/${workflowId}/steps`);
      if (response.ok) {
        const workflowSteps = await response.json();
        setSteps(workflowSteps);
      }
    } catch (error) {
      console.error('Error loading workflow steps:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const toggleStepExpansion = (stepId: string) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(stepId)) {
      newExpanded.delete(stepId);
    } else {
      newExpanded.add(stepId);
    }
    setExpandedSteps(newExpanded);
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-500" />;
      case 'running':
        return <RefreshCw className="h-4 w-4 text-blue-500 animate-spin" />;
      case 'cancelled':
        return <XCircle className="h-4 w-4 text-gray-500" />;
      default:
        return <Clock className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-500';
      case 'failed':
        return 'bg-red-500';
      case 'running':
        return 'bg-blue-500';
      case 'cancelled':
        return 'bg-gray-500';
      default:
        return 'bg-gray-300';
    }
  };

  const formatDuration = (seconds?: number) => {
    if (!seconds) return 'N/A';

    if (seconds < 60) {
      return `${Math.round(seconds)}s`;
    } else if (seconds < 3600) {
      return `${Math.round(seconds / 60)}m ${Math.round(seconds % 60)}s`;
    } else {
      const hours = Math.floor(seconds / 3600);
      const minutes = Math.floor((seconds % 3600) / 60);
      return `${hours}h ${minutes}m`;
    }
  };

  const formatTimestamp = (timestamp?: string) => {
    if (!timestamp) return 'N/A';
    return new Date(timestamp).toLocaleString();
  };

  const completedSteps = steps.filter(step => step.status === 'completed').length;
  const totalSteps = steps.length;
  const overallProgress = totalSteps > 0 ? (completedSteps / totalSteps) * 100 : 0;

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>Workflow Steps</span>
          <div className="flex items-center gap-2">
            <Badge variant="outline">
              {completedSteps}/{totalSteps} completed
            </Badge>
            <Button
              onClick={loadWorkflowSteps}
              disabled={isLoading}
              size="sm"
              variant="outline"
            >
              {isLoading ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <RefreshCw className="h-4 w-4" />
              )}
            </Button>
          </div>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Overall Progress */}
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span>Overall Progress</span>
            <span>{Math.round(overallProgress)}%</span>
          </div>
          <Progress value={overallProgress} />
        </div>

        {/* Step List */}
        <ScrollArea className="h-96">
          <div className="space-y-2">
            {steps.map((step, index) => (
              <Card key={step.step_id} className="relative">
                {/* Progress Line */}
                {index < steps.length - 1 && (
                  <div className="absolute left-6 top-12 w-0.5 h-8 bg-gray-200" />
                )}

                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    {/* Status Icon */}
                    <div className="flex-shrink-0 mt-0.5">
                      {getStatusIcon(step.status)}
                    </div>

                    {/* Step Content */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <h4 className="font-medium">{step.name}</h4>
                          <Badge
                            variant="outline"
                            className={`text-xs ${getStatusColor(step.status)} text-white border-0`}
                          >
                            {step.status}
                          </Badge>
                        </div>

                        <Button
                          onClick={() => toggleStepExpansion(step.step_id)}
                          size="sm"
                          variant="ghost"
                          className="h-6 w-6 p-0"
                        >
                          {expandedSteps.has(step.step_id) ? (
                            <ChevronDown className="h-4 w-4" />
                          ) : (
                            <ChevronRight className="h-4 w-4" />
                          )}
                        </Button>
                      </div>

                      <p className="text-sm text-muted-foreground mt-1">
                        {step.description}
                      </p>

                      {/* Timing Information */}
                      <div className="flex items-center gap-4 mt-2 text-xs text-muted-foreground">
                        {step.started_at && (
                          <span>Started: {formatTimestamp(step.started_at)}</span>
                        )}
                        {step.completed_at && (
                          <span>Completed: {formatTimestamp(step.completed_at)}</span>
                        )}
                        {step.duration_seconds && (
                          <span>Duration: {formatDuration(step.duration_seconds)}</span>
                        )}
                      </div>

                      {/* Error Message */}
                      {step.error_message && (
                        <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded text-sm text-red-700">
                          <div className="flex items-center gap-2">
                            <AlertTriangle className="h-4 w-4" />
                            <span className="font-medium">Error:</span>
                          </div>
                          <p className="mt-1">{step.error_message}</p>
                        </div>
                      )}

                      {/* Expanded Details */}
                      {expandedSteps.has(step.step_id) && (
                        <div className="mt-3 space-y-2">
                          <div className="border-t pt-2">
                            <h5 className="text-sm font-medium mb-2 flex items-center gap-2">
                              <Info className="h-4 w-4" />
                              Step Details
                            </h5>

                            <div className="grid grid-cols-2 gap-4 text-sm">
                              <div>
                                <span className="font-medium">Step ID:</span>
                                <p className="font-mono text-xs">{step.step_id}</p>
                              </div>
                              <div>
                                <span className="font-medium">Status:</span>
                                <p>{step.status}</p>
                              </div>
                            </div>

                            {step.output_data && (
                              <div className="mt-3">
                                <span className="text-sm font-medium">Output Data:</span>
                                <pre className="mt-1 p-2 bg-gray-50 rounded text-xs overflow-x-auto">
                                  {JSON.stringify(step.output_data, null, 2)}
                                </pre>
                              </div>
                            )}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </ScrollArea>

        {steps.length === 0 && !isLoading && (
          <div className="text-center py-8 text-muted-foreground">
            No workflow steps found
          </div>
        )}
      </CardContent>
    </Card>
  );
};
