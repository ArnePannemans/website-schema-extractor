import { useState } from 'react';
import { DataModel, ReportConfig, CompanyResultsCollection } from '@/types/schema';
import { generateJsonSchema } from '@/utils/schemaGenerator';
import { UrlInput } from '@/components/UrlInput';
import { CreateTemplate } from '@/components/CreateTemplate';
import { ResultsDisplay } from '@/components/ResultsDisplay';
import { Button } from '@/components/ui/button';
import { useToast } from '@/hooks/use-toast';

const Index = () => {
  const [urls, setUrls] = useState<string[]>(['']);
  const [dataModel, setDataModel] = useState<DataModel>({
    name: '',
    fields: [
      {
        id: `field-${Date.now()}`,
        name: '',
        type: 'Text',
        description: ''
      }
    ]
  });
  const [reportConfig, setReportConfig] = useState<ReportConfig>({
    title: '',
    type: 'single',
    description: ''
  });
  const [companyResults, setCompanyResults] = useState<CompanyResultsCollection>({});
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  // Generate schema when we have a template name, and at least one field with a name
  const schema = dataModel.name &&
                 dataModel.fields.length > 0 &&
                 dataModel.fields.some(field => field.name.trim()) &&
                 (reportConfig.type === 'single' || (reportConfig.type === 'list' && reportConfig.listKeyName))
    ? generateJsonSchema(dataModel, reportConfig)
    : null;

  const validUrls = urls.filter(url => url.trim());
  const canExtract = validUrls.length > 0 && schema && dataModel.fields.every(field => field.name.trim());

  const extractDataForUrl = async (url: string) => {
    try {
      const response = await fetch('http://localhost:8000/research', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url,
          schema_definition: schema,
          report_type: reportConfig.type
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        setCompanyResults(prev => ({
          ...prev,
          [url]: {
            url,
            status: 'success',
            data: data.result,
            reportType: data.report_type || 'single'
          }
        }));
      } else {
        throw new Error(data.error || 'Backend returned unsuccessful response');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setCompanyResults(prev => ({
        ...prev,
        [url]: {
          url,
          status: 'error',
          error: errorMessage
        }
      }));
    }
  };

  const extractTestDataForUrl = async (url: string) => {
    try {
      const response = await fetch('http://localhost:8000/research/test', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          url,
          schema_definition: schema,
          report_type: reportConfig.type
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        setCompanyResults(prev => ({
          ...prev,
          [url]: {
            url,
            status: 'success',
            data: data.result,
            reportType: data.report_type || 'single'
          }
        }));
      } else {
        throw new Error(data.error || 'Backend returned unsuccessful response');
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unknown error occurred';
      setCompanyResults(prev => ({
        ...prev,
        [url]: {
          url,
          status: 'error',
          error: errorMessage
        }
      }));
    }
  };

  const handleExtraction = async () => {
    if (!canExtract || !schema) {
      toast({
        title: "Incomplete Configuration",
        description: "Please complete all fields before extracting data.",
        variant: "destructive"
      });
      return;
    }

    setIsLoading(true);
    setCompanyResults({});

    // Initialize all companies as pending
    const initialResults: CompanyResultsCollection = {};
    validUrls.forEach(url => {
      initialResults[url] = {
        url,
        status: 'pending'
      };
    });
    setCompanyResults(initialResults);

    try {
      // Extract data for all URLs sequentially
      for (let i = 0; i < validUrls.length; i++) {
        const url = validUrls[i];

        // Set current URL to loading
        setCompanyResults(prev => ({
          ...prev,
          [url]: {
            ...prev[url],
            status: 'loading'
          }
        }));

        await extractDataForUrl(url);

        // Small delay between requests to be gentle on the backend
        if (i < validUrls.length - 1) {
          await new Promise(resolve => setTimeout(resolve, 500));
        }
      }

      toast({
        title: "Extraction Complete",
        description: `Data extracted for ${validUrls.length} ${validUrls.length === 1 ? 'company' : 'companies'}.`,
      });
    } catch (err) {
      toast({
        title: "Extraction Failed",
        description: "Some extractions may have failed. Check individual company results.",
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleTestExtraction = async () => {
    if (!schema) {
      toast({
        title: "Missing Schema",
        description: "Please configure your data template first.",
        variant: "destructive"
      });
      return;
    }

    setIsLoading(true);
    setCompanyResults({});

    // For test, use only the first URL or a placeholder
    const testUrl = validUrls[0] || 'https://example.com';

    setCompanyResults({
      [testUrl]: {
        url: testUrl,
        status: 'loading'
      }
    });

    try {
      await extractTestDataForUrl(testUrl);

      toast({
        title: "Test Extraction Complete",
        description: "Mock data has been loaded to test the display.",
      });
    } catch (err) {
      toast({
        title: "Test Extraction Failed",
        description: "Failed to load test data.",
        variant: "destructive"
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Web Schema Extractor
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Extract structured data from any website by creating a template and defining the data fields you want to capture.
          </p>
        </div>

        {/* URL Input */}
        <div className="mb-6">
          <UrlInput urls={urls} onUrlsChange={setUrls} />
        </div>

        {/* Configuration Panel - Full Width */}
        <div className="space-y-6 mb-6">
          <CreateTemplate
            dataModel={dataModel}
            reportConfig={reportConfig}
            schema={schema}
            onDataModelChange={setDataModel}
            onReportConfigChange={setReportConfig}
          />

          {/* Extract Button */}
          <div className="flex justify-center pt-4 space-x-4">
            <Button
              onClick={handleTestExtraction}
              disabled={!schema || isLoading}
              variant="outline"
              className="px-6 py-3 text-base font-semibold rounded-lg shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
              size="lg"
            >
              {isLoading ? 'Testing...' : 'Test with Mock Data'}
            </Button>

            <Button
              onClick={handleExtraction}
              disabled={!canExtract || isLoading}
              className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 text-lg font-semibold rounded-lg shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
              size="lg"
            >
              {isLoading ? 'Extracting...' : 'Extract Data'}
            </Button>
          </div>
        </div>

        {/* Results Panel - Full Width Below */}
        <div>
          <ResultsDisplay
            companyResults={companyResults}
            isLoading={isLoading}
          />
        </div>
      </div>
    </div>
  );
};

export default Index;
