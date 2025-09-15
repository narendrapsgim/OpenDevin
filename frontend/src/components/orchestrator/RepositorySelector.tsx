/**
 * Repository Selector Component
 *
 * Allows users to select repositories for analysis
 */

import React, { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Checkbox } from '@/components/ui/checkbox';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  Search,
  GitBranch,
  Plus,
  X,
  RefreshCw,
  Globe,
  Lock
} from 'lucide-react';

interface Repository {
  name: string;
  fullName: string;
  description?: string;
  private: boolean;
  language?: string;
  url: string;
}

interface RepositorySelectorProps {
  value: string[] | 'all_accessible';
  onChange: (repositories: string[] | 'all_accessible') => void;
}

export const RepositorySelector: React.FC<RepositorySelectorProps> = ({
  value,
  onChange
}) => {
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [filteredRepositories, setFilteredRepositories] = useState<Repository[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [customRepo, setCustomRepo] = useState('');
  const [selectedMode, setSelectedMode] = useState<'all' | 'specific'>(
    value === 'all_accessible' ? 'all' : 'specific'
  );

  useEffect(() => {
    loadRepositories();
  }, []);

  useEffect(() => {
    // Filter repositories based on search term
    const filtered = repositories.filter(repo =>
      repo.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      repo.fullName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (repo.description && repo.description.toLowerCase().includes(searchTerm.toLowerCase()))
    );
    setFilteredRepositories(filtered);
  }, [repositories, searchTerm]);

  const loadRepositories = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/orchestrator/repositories');
      if (response.ok) {
        const repos = await response.json();
        setRepositories(repos);
        setFilteredRepositories(repos);
      }
    } catch (error) {
      console.error('Error loading repositories:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleModeChange = (mode: 'all' | 'specific') => {
    setSelectedMode(mode);
    if (mode === 'all') {
      onChange('all_accessible');
    } else {
      onChange([]);
    }
  };

  const handleRepositoryToggle = (repoName: string, checked: boolean) => {
    if (Array.isArray(value)) {
      if (checked) {
        onChange([...value, repoName]);
      } else {
        onChange(value.filter(name => name !== repoName));
      }
    }
  };

  const handleAddCustomRepository = () => {
    if (customRepo.trim() && Array.isArray(value)) {
      onChange([...value, customRepo.trim()]);
      setCustomRepo('');
    }
  };

  const handleRemoveRepository = (repoName: string) => {
    if (Array.isArray(value)) {
      onChange(value.filter(name => name !== repoName));
    }
  };

  const isRepositorySelected = (repoName: string): boolean => {
    return Array.isArray(value) && value.includes(repoName);
  };

  return (
    <div className="space-y-4">
      {/* Mode Selection */}
      <div className="space-y-2">
        <Label>Repository Selection Mode</Label>
        <div className="flex gap-4">
          <div className="flex items-center space-x-2">
            <Checkbox
              id="all-repos"
              checked={selectedMode === 'all'}
              onCheckedChange={() => handleModeChange('all')}
            />
            <Label htmlFor="all-repos" className="flex items-center gap-2">
              <Globe className="h-4 w-4" />
              All Accessible Repositories
            </Label>
          </div>
          <div className="flex items-center space-x-2">
            <Checkbox
              id="specific-repos"
              checked={selectedMode === 'specific'}
              onCheckedChange={() => handleModeChange('specific')}
            />
            <Label htmlFor="specific-repos" className="flex items-center gap-2">
              <GitBranch className="h-4 w-4" />
              Specific Repositories
            </Label>
          </div>
        </div>
      </div>

      {selectedMode === 'specific' && (
        <>
          {/* Selected Repositories */}
          {Array.isArray(value) && value.length > 0 && (
            <div className="space-y-2">
              <Label>Selected Repositories ({value.length})</Label>
              <div className="flex flex-wrap gap-2">
                {value.map((repoName) => (
                  <Badge key={repoName} variant="secondary" className="flex items-center gap-1">
                    {repoName}
                    <Button
                      size="sm"
                      variant="ghost"
                      className="h-4 w-4 p-0 hover:bg-transparent"
                      onClick={() => handleRemoveRepository(repoName)}
                    >
                      <X className="h-3 w-3" />
                    </Button>
                  </Badge>
                ))}
              </div>
            </div>
          )}

          {/* Add Custom Repository */}
          <div className="space-y-2">
            <Label>Add Custom Repository</Label>
            <div className="flex gap-2">
              <Input
                value={customRepo}
                onChange={(e) => setCustomRepo(e.target.value)}
                placeholder="owner/repository or full URL"
                onKeyPress={(e) => e.key === 'Enter' && handleAddCustomRepository()}
              />
              <Button
                onClick={handleAddCustomRepository}
                disabled={!customRepo.trim()}
                size="sm"
              >
                <Plus className="h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Repository Search and List */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label>Available Repositories</Label>
              <Button
                onClick={loadRepositories}
                disabled={isLoading}
                size="sm"
                variant="outline"
              >
                {isLoading ? (
                  <RefreshCw className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                Refresh
              </Button>
            </div>

            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search repositories..."
                className="pl-10"
              />
            </div>

            <Card>
              <CardContent className="p-0">
                <ScrollArea className="h-64">
                  {isLoading ? (
                    <div className="flex items-center justify-center h-32">
                      <RefreshCw className="h-6 w-6 animate-spin" />
                    </div>
                  ) : filteredRepositories.length === 0 ? (
                    <div className="flex items-center justify-center h-32 text-muted-foreground">
                      No repositories found
                    </div>
                  ) : (
                    <div className="space-y-1 p-2">
                      {filteredRepositories.map((repo) => (
                        <div
                          key={repo.fullName}
                          className="flex items-center space-x-3 p-2 rounded-md hover:bg-muted/50"
                        >
                          <Checkbox
                            id={repo.fullName}
                            checked={isRepositorySelected(repo.fullName)}
                            onCheckedChange={(checked) =>
                              handleRepositoryToggle(repo.fullName, checked as boolean)
                            }
                          />
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <Label
                                htmlFor={repo.fullName}
                                className="font-medium cursor-pointer"
                              >
                                {repo.name}
                              </Label>
                              {repo.private ? (
                                <Lock className="h-3 w-3 text-muted-foreground" />
                              ) : (
                                <Globe className="h-3 w-3 text-muted-foreground" />
                              )}
                              {repo.language && (
                                <Badge variant="outline" className="text-xs">
                                  {repo.language}
                                </Badge>
                              )}
                            </div>
                            <p className="text-sm text-muted-foreground truncate">
                              {repo.fullName}
                            </p>
                            {repo.description && (
                              <p className="text-xs text-muted-foreground truncate">
                                {repo.description}
                              </p>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </div>
        </>
      )}

      {selectedMode === 'all' && (
        <div className="p-4 bg-muted/50 rounded-md">
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Globe className="h-4 w-4" />
            All repositories you have access to will be analyzed. This includes both public and private repositories across all connected platforms (GitHub, GitLab, etc.).
          </div>
        </div>
      )}
    </div>
  );
};
