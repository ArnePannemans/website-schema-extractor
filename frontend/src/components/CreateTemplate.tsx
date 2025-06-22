import { DataModel, ReportConfig, Field, SchemaDefinition } from '@/types/schema';
import { FieldRow } from './FieldRow';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group';
import { Plus, ChevronDown, ChevronRight } from 'lucide-react';
import { useEffect, useState } from 'react';

interface CreateTemplateProps {
  dataModel: DataModel;
  reportConfig: ReportConfig;
  schema: SchemaDefinition | null;
  onDataModelChange: (dataModel: DataModel) => void;
  onReportConfigChange: (config: ReportConfig) => void;
}

export const CreateTemplate = ({
  dataModel,
  reportConfig,
  schema,
  onDataModelChange,
  onReportConfigChange
}: CreateTemplateProps) => {
  const [showJsonPreview, setShowJsonPreview] = useState(false);

  // Sanitize name by replacing spaces with underscores and removing special characters
  const sanitizeName = (name: string): string => {
    return name.replace(/\s+/g, '_').replace(/[^a-zA-Z0-9_]/g, '');
  };

  // Update list key name when report type changes
  useEffect(() => {
    if (reportConfig.type === 'list' && !reportConfig.listKeyName) {
      onReportConfigChange({
        ...reportConfig,
        listKeyName: 'schema_objects'
      });
    }
  }, [reportConfig.type, reportConfig.listKeyName, onReportConfigChange]);

  const addField = () => {
    const newField: Field = {
      id: `field-${Date.now()}`,
      name: '',
      type: 'Text',
      description: ''
    };

    onDataModelChange({
      ...dataModel,
      fields: [...dataModel.fields, newField]
    });
  };

  const updateField = (updatedField: Field) => {
    onDataModelChange({
      ...dataModel,
      fields: dataModel.fields.map(field =>
        field.id === updatedField.id ? updatedField : field
      )
    });
  };

  const deleteField = (fieldId: string) => {
    onDataModelChange({
      ...dataModel,
      fields: dataModel.fields.filter(field => field.id !== fieldId)
    });
  };

  const fieldsSectionTitle = 'Item Definition';

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center font-semibold text-xs">
          2
        </div>
        <h2 className="text-lg font-semibold text-gray-900">Create Report Template</h2>
      </div>

      <div className="space-y-6">
        {/* Template Information Section */}
        <div className="bg-gray-50 rounded-lg p-4 space-y-4">
          <h3 className="text-sm font-medium text-gray-900 mb-3">Template Information</h3>

          <div>
            <Label htmlFor="report-name" className="text-sm font-medium text-gray-700 mb-1 block">
              Report Name
            </Label>
            <Input
              id="report-name"
              placeholder="report_name"
              value={dataModel.name}
              onChange={(e) => onDataModelChange({ ...dataModel, name: sanitizeName(e.target.value) })}
            />
          </div>

          <div>
            <Label htmlFor="report-description" className="text-sm font-medium text-gray-700 mb-1 block">
              Description
            </Label>
            <Input
              id="report-description"
              placeholder="Describe what this report should capture"
              value={reportConfig.description || ''}
              onChange={(e) => onReportConfigChange({ ...reportConfig, description: e.target.value })}
            />
          </div>

          <div>
            <Label className="text-sm font-medium text-gray-700 mb-2 block">What are you extracting?</Label>
            <ToggleGroup
              type="single"
              value={reportConfig.type}
              onValueChange={(value: 'single' | 'list') => {
                if (value) { // Prevent deselection
                  onReportConfigChange({
                    ...reportConfig,
                    type: value,
                    listKeyName: value === 'single' ? undefined : 'schema_objects'
                  });
                }
              }}
              className="grid grid-cols-2"
            >
              <ToggleGroupItem value="single" aria-label="Select single item" className="flex-col items-start h-auto p-3 data-[state=on]:bg-blue-50 data-[state=on]:border-blue-300 border">
                <p className="font-semibold text-sm">Single Item</p>
                <p className="font-normal text-xs text-gray-500 text-left">Company analysis, product page, etc.</p>
              </ToggleGroupItem>
              <ToggleGroupItem value="list" aria-label="Select multiple items" className="flex-col items-start h-auto p-3 data-[state=on]:bg-blue-50 data-[state=on]:border-blue-300 border">
                <p className="font-semibold text-sm">Multiple Items</p>
                <p className="font-normal text-xs text-gray-500 text-left">All job postings, a list of products, etc.</p>
              </ToggleGroupItem>
            </ToggleGroup>
          </div>
        </div>

        {/* Dynamic Fields Section */}
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <div className="mb-4">
            <h3 className="text-sm font-medium text-gray-900">{fieldsSectionTitle}</h3>
          </div>

          {/* Column Headers */}
          <div className="grid grid-cols-12 gap-2 mb-2 pb-2 border-b border-gray-100">
            <div className="col-span-3">
              <Label className="text-xs font-medium text-gray-600 uppercase tracking-wide">
                Field Name
              </Label>
            </div>
            <div className="col-span-3">
              <Label className="text-xs font-medium text-gray-600 uppercase tracking-wide">
                Type
              </Label>
            </div>
            <div className="col-span-5">
              <Label className="text-xs font-medium text-gray-600 uppercase tracking-wide">
                Description
              </Label>
            </div>
            <div className="col-span-1"></div>
          </div>

          <div className="space-y-3 mb-4">
            {dataModel.fields.map((field) => (
              <FieldRow
                key={field.id}
                field={field}
                onUpdate={updateField}
                onDelete={deleteField}
              />
            ))}
          </div>

          <div className="border-t border-gray-100 pt-3">
            <Button
              onClick={addField}
              variant="outline"
              size="sm"
              className="border-dashed border-gray-300 text-gray-600 hover:border-blue-400 hover:text-blue-600 text-sm"
            >
              <Plus size={14} className="mr-1" />
              Add Field
            </Button>
          </div>
        </div>

        {/* JSON Schema Preview Toggle */}
        <div className="pt-2 border-t border-gray-100">
          <Button
            onClick={() => setShowJsonPreview(!showJsonPreview)}
            variant="ghost"
            size="sm"
            className="text-gray-600 hover:text-gray-800 p-0 h-auto font-normal"
          >
            {showJsonPreview ? (
              <ChevronDown className="h-4 w-4 mr-1" />
            ) : (
              <ChevronRight className="h-4 w-4 mr-1" />
            )}
            JSON Schema Preview
          </Button>

          {showJsonPreview && (
            <div className="mt-3">
              {schema ? (
                <div className="bg-gray-50 rounded-md p-4 border border-gray-200">
                  <pre className="text-sm text-gray-700 overflow-auto max-h-64">
                    {JSON.stringify(schema, null, 2)}
                  </pre>
                </div>
              ) : (
                <div className="bg-gray-50 rounded-md p-4 border border-gray-200 text-center">
                  <p className="text-gray-500 text-sm">
                    Complete the data model and report configuration to see the generated schema
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
