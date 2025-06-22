import { useState } from 'react';
import { CompanyResultsCollection, ExtractionResult } from '@/types/schema';
import { Globe, AlertCircle, Loader2, Download, Table as TableIcon } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import * as XLSX from 'xlsx';

interface ResultsDisplayProps {
  companyResults: CompanyResultsCollection;
  isLoading: boolean;
}

interface TableRow {
  website: string;
  [key: string]: any;
}

// Helper function to flatten nested objects for table display
const flattenObject = (obj: any, prefix = ''): any => {
  const flattened: any = {};

  for (const key in obj) {
    if (obj.hasOwnProperty(key)) {
      const value = obj[key];
      const newKey = prefix ? `${prefix}.${key}` : key;

      if (Array.isArray(value)) {
        // Format arrays with dashes and line breaks for better readability
        flattened[newKey] = value.map(item => `- ${item}`).join('\n');
      } else if (typeof value === 'object' && value !== null) {
        Object.assign(flattened, flattenObject(value, newKey));
      } else {
        flattened[newKey] = value;
      }
    }
  }

  return flattened;
};

// Convert results to table format
const prepareTableData = (companyResults: CompanyResultsCollection): TableRow[] => {
  const tableData: TableRow[] = [];

  Object.entries(companyResults).forEach(([url, result]) => {
    if (result.status === 'success' && result.data) {
      if (result.reportType === 'list') {
        // Handle list results - create one row per item
        Object.entries(result.data).forEach(([listKey, items]) => {
          if (Array.isArray(items)) {
            items.forEach((item) => {
              const flatItem = flattenObject(item);
              tableData.push({
                website: url, // Keep for export but hide from view
                ...flatItem
              });
            });
          }
        });
      } else {
        // Handle single object results
        const flatData = flattenObject(result.data);
        tableData.push({
          website: url, // Keep for export but hide from view
          ...flatData
        });
      }
    }
  });

  return tableData;
};

// Get all unique columns from the data (excluding internal columns from view)
const getTableColumns = (data: TableRow[], forExport: boolean = false): string[] => {
  const columns = new Set<string>();
  data.forEach(row => {
    Object.keys(row).forEach(key => columns.add(key));
  });

  const allColumns = Array.from(columns).sort();

  if (forExport) {
    // Include all columns for export
    return allColumns;
  } else {
    // Hide internal columns from view
    return allColumns.filter(col => col !== 'website');
  }
};

// Export to Excel function
const exportToExcel = (data: TableRow[], filename: string = 'extraction-results') => {
  if (data.length === 0) {
    alert('No data to export');
    return;
  }

  const worksheet = XLSX.utils.json_to_sheet(data);
  const workbook = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(workbook, worksheet, 'Results');

  // Auto-size columns
  const colWidths = getTableColumns(data, true).map(col => {
    const maxLength = Math.max(
      col.length,
      ...data.map(row => String(row[col] || '').length)
    );
    return { wch: Math.min(Math.max(maxLength, 10), 50) };
  });
  worksheet['!cols'] = colWidths;

  XLSX.writeFile(workbook, `${filename}.xlsx`);
};

// Table View Component - one table per website with all states
const TableView = ({ companyResults }: { companyResults: CompanyResultsCollection }) => {
  const [expandedRawData, setExpandedRawData] = useState<Set<string>>(new Set());

  const toggleRawData = (url: string) => {
    const newExpanded = new Set(expandedRawData);
    if (newExpanded.has(url)) {
      newExpanded.delete(url);
    } else {
      newExpanded.add(url);
    }
    setExpandedRawData(newExpanded);
  };

  const companies = Object.entries(companyResults);

  if (companies.length === 0) {
    return (
      <div className="bg-gray-50 rounded-md p-8 border border-gray-200 text-center">
        <TableIcon className="mx-auto h-12 w-12 text-gray-400 mb-4" />
        <p className="text-gray-500 text-sm">No data available</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {companies.map(([url, result]) => {
        // Handle loading and error states
        if (result.status === 'loading') {
          return (
            <div key={url} className="border border-blue-200 rounded-lg bg-blue-50 p-4">
              <div className="flex items-center gap-3">
                <Loader2 className="h-4 w-4 text-blue-600 animate-spin" />
                <Globe className="h-4 w-4 text-gray-500" />
                <span className="font-medium text-gray-900 text-sm">{url}</span>
                <span className="text-blue-600 text-xs">Extracting data...</span>
              </div>
            </div>
          );
        }

        if (result.status === 'error') {
          return (
            <div key={url} className="border border-red-200 rounded-lg bg-red-50 p-4">
              <div className="flex items-center gap-3">
                <AlertCircle className="h-4 w-4 text-red-600" />
                <Globe className="h-4 w-4 text-gray-500" />
                <span className="font-medium text-gray-900 text-sm">{url}</span>
                <span className="text-red-600 text-xs">{result.error || 'Extraction failed'}</span>
              </div>
            </div>
          );
        }

        if (result.status === 'pending') {
          return (
            <div key={url} className="border border-gray-200 rounded-lg bg-gray-50 p-4">
              <div className="flex items-center gap-3">
                <div className="h-2 w-2 bg-gray-400 rounded-full" />
                <Globe className="h-4 w-4 text-gray-500" />
                <span className="font-medium text-gray-900 text-sm">{url}</span>
                <span className="text-gray-500 text-xs">Waiting in queue...</span>
              </div>
            </div>
          );
        }

        // Handle successful extractions
        if (result.status !== 'success' || !result.data) return null;
        // Prepare data for this specific website
        const websiteData: TableRow[] = [];

        if (result.reportType === 'list') {
          // Handle list results
          Object.entries(result.data).forEach(([listKey, items]) => {
            if (Array.isArray(items)) {
              items.forEach((item) => {
                const flatItem = flattenObject(item);
                websiteData.push(flatItem);
              });
            }
          });
        } else {
          // Handle single object results
          const flatData = flattenObject(result.data);
          websiteData.push(flatData);
        }

        if (websiteData.length === 0) return null;

                const columns = getTableColumns(websiteData, false);

        // Smart column sizing based on content type and length
        const getColumnWidth = (column: string, data: TableRow[]) => {
          const maxContentLength = Math.max(
            column.length,
            ...data.map(row => String(row[column] || '').length)
          );

          // Categorize columns by likely content type
          if (column.toLowerCase().includes('id') || column.toLowerCase().includes('index')) {
            return '80px'; // Very narrow for IDs
          } else if (column.toLowerCase().includes('name') || column.toLowerCase().includes('title')) {
            return '200px'; // Medium for names/titles
          } else if (column.toLowerCase().includes('description') || maxContentLength > 100) {
            return 'auto'; // Flexible for long text
          } else if (maxContentLength < 20) {
            return '120px'; // Narrow for short content
          } else {
            return '180px'; // Default medium width
          }
        };

        return (
          <div key={url} className="border border-gray-200 rounded-lg overflow-hidden">
            {/* Website Header */}
            <div className="bg-gray-50 px-4 py-3 border-b border-gray-200">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Globe className="h-4 w-4 text-gray-500" />
                  <h4 className="font-medium text-gray-900 text-sm">{url}</h4>
                  <span className="text-xs text-green-600 bg-green-100 px-2 py-1 rounded">
                    {websiteData.length} {websiteData.length === 1 ? 'item' : 'items'}
                  </span>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => toggleRawData(url)}
                  className="text-xs h-auto py-1 px-2 text-gray-500 hover:text-gray-700"
                >
                  {expandedRawData.has(url) ? '📋 Hide Raw Data' : '🔍 View Raw Data'}
                </Button>
              </div>
            </div>

            {/* Data Table */}
            <div className="overflow-x-auto">
              <Table className="w-full min-w-max">
                <TableHeader>
                  <TableRow>
                    {columns.map(column => (
                      <TableHead
                        key={column}
                        className="font-semibold px-3 py-2"
                        style={{
                          width: getColumnWidth(column, websiteData),
                          minWidth: '100px'
                        }}
                      >
                        <div className="truncate" title={column.charAt(0).toUpperCase() + column.slice(1).replace(/([A-Z])/g, ' $1')}>
                          {column.charAt(0).toUpperCase() + column.slice(1).replace(/([A-Z])/g, ' $1')}
                        </div>
                      </TableHead>
                    ))}
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {websiteData.map((row, index) => (
                    <TableRow key={index}>
                      {columns.map(column => (
                        <TableCell key={column} className="px-3 py-2 align-top" style={{ maxWidth: '300px' }}>
                          <div className="whitespace-pre-line break-words text-sm" title={String(row[column] || '')}>
                            {row[column] || '-'}
                          </div>
                        </TableCell>
                      ))}
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>

            {/* Raw Data Section */}
            {expandedRawData.has(url) && (
              <div className="border-t border-gray-200 bg-gray-50 p-4">
                <h5 className="text-xs font-medium text-gray-700 mb-2">Raw Extracted Data:</h5>
                <pre className="text-xs text-gray-600 overflow-auto bg-white p-3 rounded border max-h-64">
                  {JSON.stringify(result.data, null, 2)}
                </pre>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
};



export const ResultsDisplay = ({ companyResults, isLoading }: ResultsDisplayProps) => {
  const companies = Object.entries(companyResults);
  const tableData = prepareTableData(companyResults);
  const hasData = tableData.length > 0;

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
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-gray-900">Extraction Results</h3>
        {hasData && (
          <Button
            onClick={() => exportToExcel(tableData, 'website-extraction-results')}
            variant="outline"
            size="sm"
            className="flex items-center gap-2"
          >
            <Download className="h-4 w-4" />
            Export to Excel
          </Button>
        )}
      </div>

                  <TableView companyResults={companyResults} />
    </div>
  );
};
