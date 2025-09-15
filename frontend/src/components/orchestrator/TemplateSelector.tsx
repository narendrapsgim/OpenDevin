/**
 * Template Selector Component
 *
 * Allows users to select and configure YAML templates
 */

import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
  FileText,
  Download,
  Upload,
  Eye,
  Settings,
  CheckCircle,
  AlertTriangle,
  ExternalLink
} from 'lucide-react';

interface TemplateSelectorProps {
  templateType: string;
  templateContent?: string;
  parameters: Record<string, any>;
  onTemplateContentChange: (content: string) => void;
  onParametersChange: (parameters: Record<string, any>) => void;
}

interface TemplateInfo {
  name: string;
  description: string;
  tags: string[];
  parameters: TemplateParameter[];
  exampleContent?: string;
}

interface TemplateParameter {
  name: string;
  type: string;
  description: string;
  required: boolean;
  defaultValue?: any;
  possibleValues?: any[];
}

const templateDescriptions: Record<string, TemplateInfo> = {
  kubernetes: {
    name: 'Kubernetes Deployment',
    description: 'Creates Kubernetes deployment and service manifests',
    tags: ['container', 'orchestration', 'cloud-native'],
    parameters: [
      { name: 'app_name', type: 'string', description: 'Application name', required: true },
      { name: 'image_name', type: 'string', description: 'Docker image name', required: true },
      { name: 'replicas', type: 'number', description: 'Number of replicas', required: false, defaultValue: 3 },
      { name: 'container_port', type: 'number', description: 'Container port', required: false, defaultValue: 8080 },
      { name: 'service_port', type: 'number', description: 'Service port', required: false, defaultValue: 80 }
    ]
  },
  helm: {
    name: 'Helm Chart',
    description: 'Generates Helm chart values and templates',
    tags: ['kubernetes', 'package-manager', 'templating'],
    parameters: [
      { name: 'chart_name', type: 'string', description: 'Helm chart name', required: true },
      { name: 'image_repository', type: 'string', description: 'Docker image repository', required: true },
      { name: 'service_port', type: 'number', description: 'Service port', required: false, defaultValue: 80 }
    ]
  },
  github_actions: {
    name: 'GitHub Actions CI/CD',
    description: 'Creates GitHub Actions workflow for CI/CD',
    tags: ['ci-cd', 'automation', 'github'],
    parameters: [
      { name: 'languages', type: 'array', description: 'Programming languages', required: true },
      { name: 'build_tools', type: 'array', description: 'Build tools', required: false },
      { name: 'docker_build', type: 'boolean', description: 'Build Docker image', required: false, defaultValue: false }
    ]
  },
  docker_compose: {
    name: 'Docker Compose',
    description: 'Creates Docker Compose configuration for multi-container applications',
    tags: ['docker', 'containers', 'development'],
    parameters: [
      { name: 'app_name', type: 'string', description: 'Application name', required: true },
      { name: 'database_type', type: 'string', description: 'Database type', required: false, possibleValues: ['postgres', 'mysql', 'none'] },
      { name: 'redis_enabled', type: 'boolean', description: 'Enable Redis', required: false, defaultValue: false }
    ]
  }
};

export const TemplateSelector: React.FC<TemplateSelectorProps> = ({
  templateType,
  templateContent,
  parameters,
  onTemplateContentChange,
  onParametersChange
}) => {
  const [activeTab, setActiveTab] = useState('built-in');
  const [availableTemplates, setAvailableTemplates] = useState<Record<string, TemplateInfo>>({});
  const [customTemplate, setCustomTemplate] = useState(templateContent || '');
  const [templateUrl, setTemplateUrl] = useState('');
  const [validationResult, setValidationResult] = useState<any>(null);

  useEffect(() => {
    loadAvailableTemplates();
  }, []);

  useEffect(() => {
    if (activeTab === 'built-in' && templateType in templateDescriptions) {
      // Load built-in template
      loadBuiltInTemplate(templateType);
    }
  }, [templateType, activeTab]);

  const loadAvailableTemplates = async () => {
    try {
      const response = await fetch('/api/orchestrator/templates');
      if (response.ok) {
        const templates = await response.json();
        setAvailableTemplates({ ...templateDescriptions, ...templates });
      } else {
        setAvailableTemplates(templateDescriptions);
      }
    } catch (error) {
      console.error('Error loading templates:', error);
      setAvailableTemplates(templateDescriptions);
    }
  };

  const loadBuiltInTemplate = async (type: string) => {
    try {
      const response = await fetch(`/api/orchestrator/templates/${type}`);
      if (response.ok) {
        const template = await response.json();
        onTemplateContentChange(template.content);

        // Initialize parameters with default values
        const defaultParams: Record<string, any> = {};
        template.parameters?.forEach((param: TemplateParameter) => {
          if (param.defaultValue !== undefined) {
            defaultParams[param.name] = param.defaultValue;
          }
        });
        onParametersChange({ ...defaultParams, ...parameters });
      }
    } catch (error) {
      console.error('Error loading built-in template:', error);
    }
  };

  const handleCustomTemplateChange = (content: string) => {
    setCustomTemplate(content);
    onTemplateContentChange(content);
  };

  const handleLoadFromUrl = async () => {
    if (!templateUrl.trim()) return;

    try {
      const response = await fetch(templateUrl);
      if (response.ok) {
        const content = await response.text();
        handleCustomTemplateChange(content);
        setTemplateUrl('');
      } else {
        throw new Error('Failed to fetch template from URL');
      }
    } catch (error) {
      console.error('Error loading template from URL:', error);
    }
  };

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        handleCustomTemplateChange(content);
      };
      reader.readAsText(file);
    }
  };

  const validateTemplate = async () => {
    if (!templateContent) return;

    try {
      const response = await fetch('/api/orchestrator/templates/validate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          template_content: templateContent,
          template_type: templateType
        })
      });

      if (response.ok) {
        const result = await response.json();
        setValidationResult(result);
      }
    } catch (error) {
      console.error('Error validating template:', error);
    }
  };

  const handleParameterChange = (paramName: string, value: any) => {
    onParametersChange({
      ...parameters,
      [paramName]: value
    });
  };

  const renderParameterInput = (param: TemplateParameter) => {
    const value = parameters[param.name] ?? param.defaultValue ?? '';

    switch (param.type) {
      case 'boolean':
        return (
          <Select
            value={value.toString()}
            onValueChange={(val) => handleParameterChange(param.name, val === 'true')}
          >
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="true">True</SelectItem>
              <SelectItem value="false">False</SelectItem>
            </SelectContent>
          </Select>
        );

      case 'number':
        return (
          <Input
            type="number"
            value={value}
            onChange={(e) => handleParameterChange(param.name, parseInt(e.target.value) || 0)}
          />
        );

      case 'array':
        return (
          <Textarea
            value={Array.isArray(value) ? value.join(', ') : value}
            onChange={(e) => handleParameterChange(param.name, e.target.value.split(',').map(s => s.trim()))}
            placeholder="Enter comma-separated values"
            rows={2}
          />
        );

      default:
        if (param.possibleValues) {
          return (
            <Select
              value={value}
              onValueChange={(val) => handleParameterChange(param.name, val)}
            >
              <SelectTrigger>
                <SelectValue placeholder="Select value" />
              </SelectTrigger>
              <SelectContent>
                {param.possibleValues.map((option) => (
                  <SelectItem key={option} value={option}>
                    {option}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          );
        }

        return (
          <Input
            value={value}
            onChange={(e) => handleParameterChange(param.name, e.target.value)}
          />
        );
    }
  };

  const currentTemplate = availableTemplates[templateType];

  return (
    <div className="space-y-4">
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="built-in">Built-in Templates</TabsTrigger>
          <TabsTrigger value="custom">Custom Template</TabsTrigger>
          <TabsTrigger value="parameters">Parameters</TabsTrigger>
        </TabsList>

        <TabsContent value="built-in" className="space-y-4">
          {currentTemplate && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5" />
                  {currentTemplate.name}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <p className="text-sm text-muted-foreground">
                  {currentTemplate.description}
                </p>

                <div className="flex flex-wrap gap-2">
                  {currentTemplate.tags.map((tag) => (
                    <Badge key={tag} variant="secondary">
                      {tag}
                    </Badge>
                  ))}
                </div>

                <div className="space-y-2">
                  <Label>Template Parameters ({currentTemplate.parameters.length})</Label>
                  <div className="text-sm text-muted-foreground">
                    {currentTemplate.parameters.map((param) => (
                      <div key={param.name} className="flex items-center gap-2">
                        <span className="font-mono">{param.name}</span>
                        <Badge variant="outline" className="text-xs">
                          {param.type}
                        </Badge>
                        {param.required && (
                          <Badge variant="destructive" className="text-xs">
                            required
                          </Badge>
                        )}
                        <span>- {param.description}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="flex gap-2">
                  <Button
                    onClick={() => setActiveTab('parameters')}
                    variant="outline"
                    size="sm"
                  >
                    <Settings className="h-4 w-4 mr-2" />
                    Configure Parameters
                  </Button>
                  <Button
                    onClick={validateTemplate}
                    variant="outline"
                    size="sm"
                  >
                    <CheckCircle className="h-4 w-4 mr-2" />
                    Validate Template
                  </Button>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="custom" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Custom Template</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label>Load from URL</Label>
                <div className="flex gap-2">
                  <Input
                    value={templateUrl}
                    onChange={(e) => setTemplateUrl(e.target.value)}
                    placeholder="https://example.com/template.yaml"
                  />
                  <Button
                    onClick={handleLoadFromUrl}
                    disabled={!templateUrl.trim()}
                    size="sm"
                  >
                    <Download className="h-4 w-4" />
                  </Button>
                </div>
              </div>

              <div className="space-y-2">
                <Label>Upload File</Label>
                <Input
                  type="file"
                  accept=".yaml,.yml,.json"
                  onChange={handleFileUpload}
                />
              </div>

              <div className="space-y-2">
                <Label>Template Content</Label>
                <Textarea
                  value={customTemplate}
                  onChange={(e) => handleCustomTemplateChange(e.target.value)}
                  placeholder="Paste your YAML template here..."
                  rows={12}
                  className="font-mono text-sm"
                />
              </div>

              <div className="flex gap-2">
                <Button
                  onClick={validateTemplate}
                  variant="outline"
                  size="sm"
                >
                  <CheckCircle className="h-4 w-4 mr-2" />
                  Validate Template
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="parameters" className="space-y-4">
          {currentTemplate && currentTemplate.parameters.length > 0 ? (
            <Card>
              <CardHeader>
                <CardTitle>Template Parameters</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {currentTemplate.parameters.map((param) => (
                  <div key={param.name} className="space-y-2">
                    <div className="flex items-center gap-2">
                      <Label htmlFor={param.name}>{param.name}</Label>
                      <Badge variant="outline" className="text-xs">
                        {param.type}
                      </Badge>
                      {param.required && (
                        <Badge variant="destructive" className="text-xs">
                          required
                        </Badge>
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground">
                      {param.description}
                    </p>
                    {renderParameterInput(param)}
                  </div>
                ))}
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="p-6 text-center text-muted-foreground">
                No parameters available for this template
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>

      {/* Validation Results */}
      {validationResult && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              {validationResult.valid ? (
                <CheckCircle className="h-5 w-5 text-green-500" />
              ) : (
                <AlertTriangle className="h-5 w-5 text-red-500" />
              )}
              Validation Results
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {validationResult.valid ? (
              <Alert>
                <CheckCircle className="h-4 w-4" />
                <AlertDescription>
                  Template is valid and ready to use.
                </AlertDescription>
              </Alert>
            ) : (
              <Alert>
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  <div className="space-y-1">
                    <p>Template validation failed:</p>
                    <ul className="list-disc list-inside text-sm">
                      {validationResult.errors?.map((error: string, index: number) => (
                        <li key={index}>{error}</li>
                      ))}
                    </ul>
                  </div>
                </AlertDescription>
              </Alert>
            )}

            {validationResult.warnings && validationResult.warnings.length > 0 && (
              <Alert>
                <AlertTriangle className="h-4 w-4" />
                <AlertDescription>
                  <div className="space-y-1">
                    <p>Warnings:</p>
                    <ul className="list-disc list-inside text-sm">
                      {validationResult.warnings.map((warning: string, index: number) => (
                        <li key={index}>{warning}</li>
                      ))}
                    </ul>
                  </div>
                </AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
};
