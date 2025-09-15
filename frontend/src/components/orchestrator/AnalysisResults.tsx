/**
 * Analysis Results Component
 *
 * Displays tech stack analysis results from repositories
 */

import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  GitBranch,
  Code,
  Package,
  Settings,
  Database,
  Globe,
  Shield,
  ChevronDown,
  ChevronRight,
  ExternalLink,
  Download
} from 'lucide-react';

interface TechStackAnalysis {
  project_name: string;
  languages: string[];
  frameworks: string[];
  dependencies: string[];
  build_tools: string[];
  detected_ports: number[];
  environment_variables: Record<string, string>;
  secrets_detected: boolean;
  database_technologies: string[];
  cloud_services: string[];
  container_technologies: string[];
  ci_cd_tools: string[];
  testing_frameworks: string[];
  documentation_files: string[];
  license_type?: string;
  repository_size_mb: number;
  last_commit_date?: string;
  main_branch: string;
  contributors_count: number;
}

interface AnalysisResultsProps {
  results: Record<string, TechStackAnalysis>;
}

export const AnalysisResults: React.FC<AnalysisResultsProps> = ({
  results
}) => {
  const [expandedRepos, setExpandedRepos] = useState<Set<string>>(new Set());
  const [selectedRepo, setSelectedRepo] = useState<string | null>(null);

  const toggleRepoExpansion = (repoName: string) => {
    const newExpanded = new Set(expandedRepos);
    if (newExpanded.has(repoName)) {
      newExpanded.delete(repoName);
    } else {
      newExpanded.add(repoName);
    }
    setExpandedRepos(newExpanded);
  };

  const exportResults = () => {
    const dataStr = JSON.stringify(results, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'tech-stack-analysis.json';
    link.click();
    URL.revokeObjectURL(url);
  };

  const getLanguageColor = (language: string) => {
    const colors: Record<string, string> = {
      javascript: 'bg-yellow-500',
      typescript: 'bg-blue-500',
      python: 'bg-green-500',
      java: 'bg-orange-500',
      go: 'bg-cyan-500',
      rust: 'bg-orange-600',
      php: 'bg-purple-500',
      ruby: 'bg-red-500',
      csharp: 'bg-purple-600',
      cpp: 'bg-blue-600'
    };
    return colors[language.toLowerCase()] || 'bg-gray-500';
  };

  const formatFileSize = (sizeInMB: number) => {
    if (sizeInMB < 1) {
      return `${Math.round(sizeInMB * 1024)} KB`;
    } else if (sizeInMB < 1024) {
      return `${Math.round(sizeInMB)} MB`;
    } else {
      return `${Math.round(sizeInMB / 1024 * 10) / 10} GB`;
    }
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString();
  };

  const repositoryNames = Object.keys(results);

  if (repositoryNames.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Code className="h-5 w-5" />
            Analysis Results
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-muted-foreground">
            No analysis results available
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Code className="h-5 w-5" />
            Analysis Results ({repositoryNames.length})
          </div>
          <Button onClick={exportResults} size="sm" variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs value={selectedRepo || 'overview'} onValueChange={setSelectedRepo}>
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="detailed" disabled={!selectedRepo}>
              {selectedRepo ? `Details: ${selectedRepo.split('/').pop()}` : 'Select Repository'}
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <ScrollArea className="h-96">
              <div className="space-y-3">
                {repositoryNames.map((repoName) => {
                  const analysis = results[repoName];
                  const isExpanded = expandedRepos.has(repoName);

                  return (
                    <Card key={repoName} className="cursor-pointer hover:shadow-md transition-shadow">
                      <CardContent className="p-4">
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <Button
                                onClick={() => toggleRepoExpansion(repoName)}
                                size="sm"
                                variant="ghost"
                                className="h-6 w-6 p-0"
                              >
                                {isExpanded ? (
                                  <ChevronDown className="h-4 w-4" />
                                ) : (
                                  <ChevronRight className="h-4 w-4" />
                                )}
                              </Button>
                              <h4 className="font-medium">{repoName}</h4>
                              {analysis.secrets_detected && (
                                <Badge variant="destructive" className="text-xs">
                                  <Shield className="h-3 w-3 mr-1" />
                                  Secrets Detected
                                </Badge>
                              )}
                            </div>

                            <div className="flex flex-wrap gap-1 mb-2">
                              {analysis.languages.slice(0, 3).map((lang) => (
                                <Badge
                                  key={lang}
                                  className={`text-xs text-white ${getLanguageColor(lang)}`}
                                >
                                  {lang}
                                </Badge>
                              ))}
                              {analysis.languages.length > 3 && (
                                <Badge variant="outline" className="text-xs">
                                  +{analysis.languages.length - 3} more
                                </Badge>
                              )}
                            </div>

                            <div className="grid grid-cols-2 gap-4 text-sm text-muted-foreground">
                              <div>
                                <span className="font-medium">Size:</span> {formatFileSize(analysis.repository_size_mb)}
                              </div>
                              <div>
                                <span className="font-medium">Contributors:</span> {analysis.contributors_count}
                              </div>
                            </div>
                          </div>

                          <div className="flex gap-2">
                            <Button
                              onClick={() => setSelectedRepo(repoName)}
                              size="sm"
                              variant="outline"
                            >
                              View Details
                            </Button>
                          </div>
                        </div>

                        {isExpanded && (
                          <div className="mt-4 pt-4 border-t space-y-3">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                              <div>
                                <span className="font-medium">Frameworks:</span>
                                <div className="flex flex-wrap gap-1 mt-1">
                                  {analysis.frameworks.map((framework) => (
                                    <Badge key={framework} variant="secondary" className="text-xs">
                                      {framework}
                                    </Badge>
                                  ))}
                                </div>
                              </div>

                              <div>
                                <span className="font-medium">Build Tools:</span>
                                <div className="flex flex-wrap gap-1 mt-1">
                                  {analysis.build_tools.map((tool) => (
                                    <Badge key={tool} variant="outline" className="text-xs">
                                      {tool}
                                    </Badge>
                                  ))}
                                </div>
                              </div>

                              {analysis.detected_ports.length > 0 && (
                                <div>
                                  <span className="font-medium">Detected Ports:</span>
                                  <div className="flex flex-wrap gap-1 mt-1">
                                    {analysis.detected_ports.map((port) => (
                                      <Badge key={port} variant="outline" className="text-xs">
                                        {port}
                                      </Badge>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {analysis.database_technologies.length > 0 && (
                                <div>
                                  <span className="font-medium">Databases:</span>
                                  <div className="flex flex-wrap gap-1 mt-1">
                                    {analysis.database_technologies.map((db) => (
                                      <Badge key={db} variant="secondary" className="text-xs">
                                        <Database className="h-3 w-3 mr-1" />
                                        {db}
                                      </Badge>
                                    ))}
                                  </div>
                                </div>
                              )}
                            </div>
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  );
                })}
              </div>
            </ScrollArea>
          </TabsContent>

          <TabsContent value="detailed" className="space-y-4">
            {selectedRepo && results[selectedRepo] && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-medium">{selectedRepo}</h3>
                  <Button
                    onClick={() => window.open(`https://github.com/${selectedRepo}`, '_blank')}
                    size="sm"
                    variant="outline"
                  >
                    <ExternalLink className="h-4 w-4 mr-2" />
                    View Repository
                  </Button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {/* Project Information */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">Project Information</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-2 text-sm">
                      <div>
                        <span className="font-medium">Project Name:</span> {results[selectedRepo].project_name}
                      </div>
                      <div>
                        <span className="font-medium">Main Branch:</span> {results[selectedRepo].main_branch}
                      </div>
                      <div>
                        <span className="font-medium">Last Commit:</span> {formatDate(results[selectedRepo].last_commit_date)}
                      </div>
                      <div>
                        <span className="font-medium">License:</span> {results[selectedRepo].license_type || 'Not specified'}
                      </div>
                      <div>
                        <span className="font-medium">Repository Size:</span> {formatFileSize(results[selectedRepo].repository_size_mb)}
                      </div>
                      <div>
                        <span className="font-medium">Contributors:</span> {results[selectedRepo].contributors_count}
                      </div>
                    </CardContent>
                  </Card>

                  {/* Technologies */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">Technologies</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <div>
                        <span className="font-medium text-sm">Languages:</span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {results[selectedRepo].languages.map((lang) => (
                            <Badge key={lang} className={`text-xs text-white ${getLanguageColor(lang)}`}>
                              {lang}
                            </Badge>
                          ))}
                        </div>
                      </div>

                      <div>
                        <span className="font-medium text-sm">Frameworks:</span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {results[selectedRepo].frameworks.map((framework) => (
                            <Badge key={framework} variant="secondary" className="text-xs">
                              {framework}
                            </Badge>
                          ))}
                        </div>
                      </div>

                      <div>
                        <span className="font-medium text-sm">Build Tools:</span>
                        <div className="flex flex-wrap gap-1 mt-1">
                          {results[selectedRepo].build_tools.map((tool) => (
                            <Badge key={tool} variant="outline" className="text-xs">
                              {tool}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  {/* Infrastructure */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">Infrastructure</CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {results[selectedRepo].detected_ports.length > 0 && (
                        <div>
                          <span className="font-medium text-sm">Detected Ports:</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {results[selectedRepo].detected_ports.map((port) => (
                              <Badge key={port} variant="outline" className="text-xs">
                                {port}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}

                      {results[selectedRepo].database_technologies.length > 0 && (
                        <div>
                          <span className="font-medium text-sm">Databases:</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {results[selectedRepo].database_technologies.map((db) => (
                              <Badge key={db} variant="secondary" className="text-xs">
                                <Database className="h-3 w-3 mr-1" />
                                {db}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}

                      {results[selectedRepo].container_technologies.length > 0 && (
                        <div>
                          <span className="font-medium text-sm">Containers:</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {results[selectedRepo].container_technologies.map((tech) => (
                              <Badge key={tech} variant="secondary" className="text-xs">
                                {tech}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      )}
                    </CardContent>
                  </Card>

                  {/* Dependencies */}
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">Dependencies ({results[selectedRepo].dependencies.length})</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ScrollArea className="h-32">
                        <div className="space-y-1">
                          {results[selectedRepo].dependencies.map((dep) => (
                            <div key={dep} className="text-xs font-mono bg-muted p-1 rounded">
                              {dep}
                            </div>
                          ))}
                        </div>
                      </ScrollArea>
                    </CardContent>
                  </Card>
                </div>

                {/* Environment Variables */}
                {Object.keys(results[selectedRepo].environment_variables).length > 0 && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">Environment Variables</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-sm">
                        {Object.entries(results[selectedRepo].environment_variables).map(([key, value]) => (
                          <div key={key} className="flex justify-between p-2 bg-muted rounded">
                            <span className="font-mono">{key}</span>
                            <span className="font-mono text-muted-foreground">{value}</span>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                )}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
};
