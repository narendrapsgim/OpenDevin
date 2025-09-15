/**
 * Orchestrator Panel Component
 *
 * Main interface for the orchestrator functionality, allowing users to:
 * - Analyze tech stacks across repositories
 * - Generate YAML templates
 * - Monitor workflow progress
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
  Play,
  Square,
  RefreshCw,
  GitBranch,
  FileText,
  Settings,
  CheckCircle,
  XCircle,
  Clock,
  Download,
  ExternalLink
} from 'lucide-react';

import { RepositorySelector } from './RepositorySelector';
import { TemplateSelector } from './TemplateSelector';
import { WorkflowProgress } from './WorkflowProgress';
import { AnalysisResults } from './AnalysisResults';
import { GeneratedFiles } from './GeneratedFiles';

interface OrchestratorPanelProps {
  onWorkflowStart?: (workflowId: string) => void;
  onWorkflowComplete?: (workflowId: string, results: any) => void;
}

interface WorkflowConfig {
  name: string;
  description: string;
  repositories: string[] | 'all_accessible';
  templateType: string;
  templateContent?: string;
  targetRepository?: string;
  parameters: Record<string, any>;
}

interface WorkflowStatus {
  workflowId: string;
  name: string;
  status: 'created' | 'running' | 'completed' | 'failed' | 'cancelled';
  progressPercentage: number;
  currentStep?: string;
  errorMessages: string[];
  createdAt: string;
  startedAt?: string;
  completedAt?: string;
}

export const OrchestratorPanel: React.FC<OrchestratorPanelProps> = ({
  onWorkflowStart,
  onWorkflowComplete
}) => {
  const [activeTab, setActiveTab] = useState('configure');
  const [workflowConfig, setWorkflowConfig] = useState<WorkflowConfig>({
    name: '',
    description: '',
    repositories: 'all_accessible',
    templateType: 'kubernetes',
    parameters: {}
  });

  const [currentWorkflow, setCurrentWorkflow] = useState<WorkflowStatus | null>(null);
  const [workflowResults, setWorkflowResults] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Template types available
  const templateTypes = [
    { value: 'kubernetes', label: 'Kubernetes Deployment' },
    { value: 'helm', label: 'Helm Chart' },
    { value: 'github_actions', label: 'GitHub Actions CI/CD' },
    { value: 'gitlab_ci', label: 'GitLab CI/CD' },
    { value: 'docker_compose', label: 'Docker Compose' },
    { value: 'keephq', label: 'KeepHQ Workflow' },
    { value: 'backstage', label: 'Backstage Catalog' },
    { value: 'terraform', label: 'Terraform Infrastructure' },
    { value: 'ansible', label: 'Ansible Playbook' }
  ];

  const handleStartWorkflow = async () => {
    if (!workflowConfig.name.trim()) {
      setError('Workflow name is required');
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // Create workflow via API
      const response = await fetch('/api/orchestrator/workflows', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          workflow_name: workflowConfig.name,
          description: workflowConfig.description,
          repositories: workflowConfig.repositories,
          yaml_template_type: workflowConfig.templateType,
          yaml_template_content: workflowConfig.templateContent,
          target_repository: workflowConfig.targetRepository,
          parameters: workflowConfig.parameters
        })
      });

      if (!response.ok) {
        throw new Error('Failed to create workflow');
      }

      const { workflow_id } = await response.json();

      // Start workflow execution
      const executeResponse = await fetch(`/api/orchestrator/workflows/${workflow_id}/execute`, {
        method: 'POST'
      });

      if (!executeResponse.ok) {
        throw new Error('Failed to start workflow execution');
      }

      // Set up polling for workflow status
      setCurrentWorkflow({
        workflowId: workflow_id,
        name: workflowConfig.name,
        status: 'running',
        progressPercentage: 0,
        errorMessages: [],
        createdAt: new Date().toISOString()
      });

      setActiveTab('progress');
      onWorkflowStart?.(workflow_id);

      // Start polling for status updates
      pollWorkflowStatus(workflow_id);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  const pollWorkflowStatus = async (workflowId: string) => {
    const pollInterval = setInterval(async () => {
      try {
        const response = await fetch(`/api/orchestrator/workflows/${workflowId}/status`);
        if (response.ok) {
          const status: WorkflowStatus = await response.json();
          setCurrentWorkflow(status);

          if (status.status === 'completed') {
            clearInterval(pollInterval);

            // Get workflow results
            const resultsResponse = await fetch(`/api/orchestrator/workflows/${workflowId}/results`);
            if (resultsResponse.ok) {
              const results = await resultsResponse.json();
              setWorkflowResults(results);
              setActiveTab('results');
              onWorkflowComplete?.(workflowId, results);
            }
          } else if (status.status === 'failed' || status.status === 'cancelled') {
            clearInterval(pollInterval);
          }
        }
      } catch (err) {
        console.error('Error polling workflow status:', err);
      }
    }, 2000);

    // Clean up interval after 30 minutes
    setTimeout(() => clearInterval(pollInterval), 30 * 60 * 1000);
  };

  const handleCancelWorkflow = async () => {
    if (!currentWorkflow) return;

    try {
      const response = await fetch(`/api/orchestrator/workflows/${currentWorkflow.workflowId}/cancel`, {
        method: 'POST'
      });

      if (response.ok) {
        setCurrentWorkflow(prev => prev ? { ...prev, status: 'cancelled' } : null);
      }
    } catch (err) {
      console.error('Error cancelling workflow:', err);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
        return <RefreshCw className="h-4 w-4 animate-spin" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-500" />;
      case 'cancelled':
        return <Square className="h-4 w-4 text-gray-500" />;
      default:
        return <Clock className="h-4 w-4" />;
    }
  };

  return (
    <div className="w-full max-w-6xl mx-auto p-4 space-y-4">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <GitBranch className="h-5 w-5" />
            Orchestrator - Tech Stack Analysis & YAML Generation
          </CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-4">
              <TabsTrigger value="configure">Configure</TabsTrigger>
              <TabsTrigger value="progress" disabled={!currentWorkflow}>Progress</TabsTrigger>
              <TabsTrigger value="results" disabled={!workflowResults}>Results</TabsTrigger>
              <TabsTrigger value="history">History</TabsTrigger>
            </TabsList>

            <TabsContent value="configure" className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Workflow Configuration */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-lg">Workflow Configuration</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div>
                      <Label htmlFor="workflow-name">Workflow Name</Label>
                      <Input
                        id="workflow-name"
                        value={workflowConfig.name}
                        onChange={(e) => setWorkflowConfig(prev => ({ ...prev, name: e.target.value }))}
                        placeholder="e.g., Deploy MyApp to Kubernetes"
                      />
                    </div>

                    <div>
                      <Label htmlFor="workflow-description">Description</Label>
                      <Textarea
                        id="workflow-description"
                        value={workflowConfig.description}
                        onChange={(e) => setWorkflowConfig(prev => ({ ...prev, description: e.target.value }))}
                        placeholder="Describe what this workflow will accomplish..."
                        rows={3}
                      />
                    </div>

                    <div>
                      <Label htmlFor="template-type">Template Type</Label>
                      <Select
                        value={workflowConfig.templateType}
                        onValueChange={(value) => setWorkflowConfig(prev => ({ ...prev, templateType: value }))}
                      >
                        <SelectTrigger>
                          <SelectValue placeholder="Select template type" />
                        </SelectTrigger>
                        <SelectContent>
                          {templateTypes.map((template) => (
                            <SelectItem key={template.value} value={template.value}>
                              {template.label}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    </div>

                    <div>
                      <Label htmlFor="target-repo">Target Repository (Optional)</Label>
                      <Input
                        id="target-repo"
                        value={workflowConfig.targetRepository || ''}
                        onChange={(e) => setWorkflowConfig(prev => ({ ...prev, targetRepository: e.target.value }))}
                        placeholder="owner/repository"
                      />
                    </div>
                  </CardContent>
                </Card>

                {/* Repository Selection */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-lg">Repository Selection</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <RepositorySelector
                      value={workflowConfig.repositories}
                      onChange={(repositories) => setWorkflowConfig(prev => ({ ...prev, repositories }))}
                    />
                  </CardContent>
                </Card>
              </div>

              {/* Template Configuration */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg">Template Configuration</CardTitle>
                </CardHeader>
                <CardContent>
                  <TemplateSelector
                    templateType={workflowConfig.templateType}
                    templateContent={workflowConfig.templateContent}
                    parameters={workflowConfig.parameters}
                    onTemplateContentChange={(content) =>
                      setWorkflowConfig(prev => ({ ...prev, templateContent: content }))
                    }
                    onParametersChange={(parameters) =>
                      setWorkflowConfig(prev => ({ ...prev, parameters }))
                    }
                  />
                </CardContent>
              </Card>

              {/* Actions */}
              <div className="flex justify-between items-center">
                <div>
                  {error && (
                    <Alert className="max-w-md">
                      <XCircle className="h-4 w-4" />
                      <AlertDescription>{error}</AlertDescription>
                    </Alert>
                  )}
                </div>

                <div className="flex gap-2">
                  <Button
                    onClick={handleStartWorkflow}
                    disabled={isLoading || !workflowConfig.name.trim()}
                    className="flex items-center gap-2"
                  >
                    {isLoading ? (
                      <RefreshCw className="h-4 w-4 animate-spin" />
                    ) : (
                      <Play className="h-4 w-4" />
                    )}
                    Start Workflow
                  </Button>
                </div>
              </div>
            </TabsContent>

            <TabsContent value="progress" className="space-y-4">
              {currentWorkflow && (
                <>
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          {getStatusIcon(currentWorkflow.status)}
                          {currentWorkflow.name}
                        </div>
                        <Badge variant={currentWorkflow.status === 'completed' ? 'default' : 'secondary'}>
                          {currentWorkflow.status}
                        </Badge>
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-4">
                        <div>
                          <div className="flex justify-between text-sm mb-2">
                            <span>Progress</span>
                            <span>{Math.round(currentWorkflow.progressPercentage)}%</span>
                          </div>
                          <Progress value={currentWorkflow.progressPercentage} />
                        </div>

                        {currentWorkflow.currentStep && (
                          <div>
                            <Label>Current Step</Label>
                            <p className="text-sm text-muted-foreground">{currentWorkflow.currentStep}</p>
                          </div>
                        )}

                        {currentWorkflow.errorMessages.length > 0 && (
                          <Alert>
                            <XCircle className="h-4 w-4" />
                            <AlertDescription>
                              <ul className="list-disc list-inside">
                                {currentWorkflow.errorMessages.map((error, index) => (
                                  <li key={index}>{error}</li>
                                ))}
                              </ul>
                            </AlertDescription>
                          </Alert>
                        )}

                        {currentWorkflow.status === 'running' && (
                          <Button
                            onClick={handleCancelWorkflow}
                            variant="destructive"
                            size="sm"
                            className="flex items-center gap-2"
                          >
                            <Square className="h-4 w-4" />
                            Cancel Workflow
                          </Button>
                        )}
                      </div>
                    </CardContent>
                  </Card>

                  <WorkflowProgress workflowId={currentWorkflow.workflowId} />
                </>
              )}
            </TabsContent>

            <TabsContent value="results" className="space-y-4">
              {workflowResults && (
                <>
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <AnalysisResults results={workflowResults.analysis_results} />
                    <GeneratedFiles results={workflowResults.generation_results} />
                  </div>

                  <Card>
                    <CardHeader>
                      <CardTitle>Workflow Summary</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                        <div>
                          <div className="text-2xl font-bold text-blue-600">
                            {Object.keys(workflowResults.analysis_results || {}).length}
                          </div>
                          <div className="text-sm text-muted-foreground">Repositories Analyzed</div>
                        </div>
                        <div>
                          <div className="text-2xl font-bold text-green-600">
                            {Object.keys(workflowResults.generation_results || {}).length}
                          </div>
                          <div className="text-sm text-muted-foreground">Files Generated</div>
                        </div>
                        <div>
                          <div className="text-2xl font-bold text-purple-600">
                            {workflowResults.repositories?.length || 0}
                          </div>
                          <div className="text-sm text-muted-foreground">Repositories Processed</div>
                        </div>
                        <div>
                          <div className="text-2xl font-bold text-orange-600">
                            {workflowResults.error_messages?.length || 0}
                          </div>
                          <div className="text-sm text-muted-foreground">Errors</div>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                </>
              )}
            </TabsContent>

            <TabsContent value="history">
              <Card>
                <CardHeader>
                  <CardTitle>Workflow History</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-muted-foreground">
                    Workflow history will be displayed here. This feature allows you to view
                    and manage previous orchestrator workflows.
                  </p>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
};
