import { useState } from 'react';
import { CompanyResultsCollection, ExtractionResult } from '@/types/schema';
import { ChevronDown, ChevronRight, Globe, AlertCircle, Loader2 } from 'lucide-react';
import * as Collapsible from '@radix-ui/react-collapsible';

interface ResultsDisplayProps {
  companyResults: CompanyResultsCollection;
  isLoading: boolean;
}

interface FieldDisplayProps {
  label: string;
  value: any;
}

interface ResultItemProps {
  item: any;
  index: number;
  isOpen: boolean;
  onToggle: () => void;
}

interface ResultSectionProps {
  title: string;
  items: any[];
}

interface CompanyCardProps {
  url: string;
  result: any;
  isOpen: boolean;
  onToggle: () => void;
}

// Component to render individual fields with proper typing
const FieldDisplay = ({ label, value }: FieldDisplayProps) => {
  if (Array.isArray(value)) {
    return (
      <div className="mb-3">
        <span className="font-medium text-gray-700 text-sm block mb-1">
          {label}:
        </span>
        <ul className="list-disc list-inside ml-2 space-y-1">
          {value.map((item, index) => (
            <li key={index} className="text-gray-900 text-sm">
              {String(item)}
            </li>
          ))}
        </ul>
      </div>
    );
  }

  return (
    <div className="mb-3">
      <span className="font-medium text-gray-700 text-sm">
        {label}:
      </span>
      <span className="text-gray-900 text-sm ml-2">
        {String(value)}
      </span>
    </div>
  );
};

// Collapsible item component for individual data items
const ResultItem = ({ item, index, isOpen, onToggle }: ResultItemProps) => {
  const getItemTitle = () => {
    if (item.name) return item.name;
    if (item.title) return item.title;
    return `Item ${index + 1}`;
  };

  return (
    <Collapsible.Root open={isOpen} onOpenChange={onToggle}>
      <div className="border border-gray-200 rounded-lg overflow-hidden mb-2">
        <Collapsible.Trigger asChild>
          <button className="w-full px-4 py-3 bg-gray-50 hover:bg-gray-100 transition-colors duration-150 flex items-center justify-between text-left">
            <h6 className="font-medium text-gray-900 text-sm">
              {getItemTitle()}
            </h6>
            {isOpen ? (
              <ChevronDown className="h-4 w-4 text-gray-500" />
            ) : (
              <ChevronRight className="h-4 w-4 text-gray-500" />
            )}
          </button>
        </Collapsible.Trigger>

        <Collapsible.Content className="data-[state=open]:animate-slideDown data-[state=closed]:animate-slideUp overflow-hidden">
          <div className="p-4 bg-white">
            {Object.entries(item).map(([fieldKey, fieldValue]) => (
              <FieldDisplay
                key={fieldKey}
                label={fieldKey}
                value={fieldValue}
              />
            ))}
          </div>
        </Collapsible.Content>
      </div>
    </Collapsible.Root>
  );
};

// Section component for list results within a company
const ResultSection = ({ title, items }: ResultSectionProps) => {
  const [openItems, setOpenItems] = useState<Set<number>>(new Set([0]));

  const toggleItem = (index: number) => {
    const newOpenItems = new Set(openItems);
    if (newOpenItems.has(index)) {
      newOpenItems.delete(index);
    } else {
      newOpenItems.add(index);
    }
    setOpenItems(newOpenItems);
  };

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden mb-4">
      <div className="bg-gray-50 px-4 py-3 border-b border-gray-200">
        <h5 className="font-medium text-gray-900 text-sm">
          {title} ({items.length} items)
        </h5>
      </div>

      <div className="p-4">
        {items.length === 0 ? (
          <p className="text-gray-500 text-sm">No items found</p>
        ) : (
          <div className="space-y-2">
            {items.map((item, index) => (
              <ResultItem
                key={index}
                item={item}
                index={index}
                isOpen={openItems.has(index)}
                onToggle={() => toggleItem(index)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Company card component - each URL gets its own expandable card
const CompanyCard = ({ url, result, isOpen, onToggle }: CompanyCardProps) => {
  const getDisplayUrl = (url: string) => {
    try {
      const urlObj = new URL(url);
      return urlObj.hostname;
    } catch {
      return url;
    }
  };

  const getStatusIcon = () => {
    switch (result.status) {
      case 'pending':
        return <div className="h-2 w-2 bg-gray-400 rounded-full" />;
      case 'loading':
        return <Loader2 className="h-4 w-4 text-blue-500 animate-spin" />;
      case 'success':
        return <div className="h-2 w-2 bg-green-500 rounded-full" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      default:
        return null;
    }
  };

  const getStatusText = () => {
    switch (result.status) {
      case 'pending':
        return 'Waiting in queue...';
      case 'loading':
        return 'Extracting data...';
      case 'success':
        return 'Data extracted successfully';
      case 'error':
        return result.error || 'Failed to extract data';
      default:
        return 'Pending';
    }
  };

  return (
    <Collapsible.Root open={isOpen} onOpenChange={onToggle}>
      <div className="border border-gray-200 rounded-lg overflow-hidden mb-4">
        {/* Company header - always visible */}
        <Collapsible.Trigger asChild>
          <button className="w-full px-6 py-4 bg-white hover:bg-gray-50 transition-colors duration-150 flex items-center justify-between text-left border-b border-gray-100">
            <div className="flex items-center gap-3">
              <Globe className="h-5 w-5 text-gray-400" />
              <div>
                <h4 className="font-medium text-gray-900">
                  {getDisplayUrl(url)}
                </h4>
                <div className="flex items-center gap-2 mt-1">
                  {getStatusIcon()}
                  <span className="text-sm text-gray-500">
                    {getStatusText()}
                  </span>
                </div>
              </div>
            </div>
            {result.status === 'success' && (
              <div className="flex items-center gap-2">
                {isOpen ? (
                  <ChevronDown className="h-5 w-5 text-gray-500" />
                ) : (
                  <ChevronRight className="h-5 w-5 text-gray-500" />
                )}
              </div>
            )}
          </button>
        </Collapsible.Trigger>

        {/* Expandable content - only for successful extractions */}
        {result.status === 'success' && result.data && (
          <Collapsible.Content className="data-[state=open]:animate-slideDown data-[state=closed]:animate-slideUp overflow-hidden">
            <div className="p-6 bg-gray-50">
              {result.reportType === 'list' ? (
                // Handle list-based results
                <div className="space-y-4">
                  {Object.entries(result.data).map(([key, items]) => {
                    if (!Array.isArray(items)) {
                      return (
                        <div key={key} className="bg-red-50 border border-red-200 rounded-md p-4">
                          <p className="text-red-800 text-sm">
                            Expected array for {key}, but got: {typeof items}
                          </p>
                        </div>
                      );
                    }

                    return (
                      <ResultSection
                        key={key}
                        title={key}
                        items={items}
                      />
                    );
                  })}
                </div>
              ) : (
                // Handle single object result
                <div className="border border-gray-200 rounded-lg overflow-hidden bg-white">
                  <div className="bg-gray-50 px-4 py-3 border-b border-gray-200">
                    <h5 className="font-medium text-gray-900 text-sm">
                      Extracted Data
                    </h5>
                  </div>

                  <div className="p-4">
                    {Object.entries(result.data).map(([fieldKey, fieldValue]) => (
                      <FieldDisplay
                        key={fieldKey}
                        label={fieldKey}
                        value={fieldValue}
                      />
                    ))}
                  </div>
                </div>
              )}
            </div>
          </Collapsible.Content>
        )}
      </div>
    </Collapsible.Root>
  );
};

export const ResultsDisplay = ({ companyResults, isLoading }: ResultsDisplayProps) => {
  const [openCompanies, setOpenCompanies] = useState<Set<string>>(new Set());

  const toggleCompany = (url: string) => {
    const newOpenCompanies = new Set(openCompanies);
    if (newOpenCompanies.has(url)) {
      newOpenCompanies.delete(url);
    } else {
      newOpenCompanies.add(url);
    }
    setOpenCompanies(newOpenCompanies);
  };

  const companies = Object.entries(companyResults);

  if (companies.length === 0 && !isLoading) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Extraction Results</h3>
        <div className="bg-gray-50 rounded-md p-8 border border-gray-200 text-center">
          <p className="text-gray-500 text-sm">
            Results will appear here after data extraction
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h3 className="text-lg font-semibold text-gray-900 mb-6">Extraction Results</h3>

      <div className="space-y-4">
        {companies.map(([url, result]) => (
          <CompanyCard
            key={url}
            url={url}
            result={result}
            isOpen={openCompanies.has(url)}
            onToggle={() => toggleCompany(url)}
          />
        ))}
      </div>
    </div>
  );
};
