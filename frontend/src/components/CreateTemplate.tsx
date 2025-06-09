import { DataModel, ReportConfig, Field, SchemaDefinition } from '@/types/schema';
import { FieldRow } from './FieldRow';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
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

  // Update list key name when report type changes
  useEffect(() => {
    if (reportConfig.type === 'list') {
      onReportConfigChange({
        ...reportConfig,
        listKeyName: 'schema_objects'
      });
    }
  }, [reportConfig.type]);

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

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center font-semibold text-xs">
          2
        </div>
        <h2 className="text-lg font-semibold text-gray-900">Create Report Template</h2>
      </div>

      <div className="space-y-4">
        {/* Report Name at the top */}
        <div>
          <Label htmlFor="report-name" className="text-sm font-medium text-gray-700 mb-1 block">
            Report Name
          </Label>
          <Input
            id="report-name"
            placeholder=""
            value={dataModel.name}
            onChange={(e) => onDataModelChange({ ...dataModel, name: e.target.value })}
          />
        </div>

        {/* Report Description */}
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

        {/* Fields Section */}
        <div>
          <Label className="text-sm font-medium text-gray-700 mb-2 block">
            Fields
          </Label>

          <div className="space-y-2 mb-3">
            {dataModel.fields.map((field) => (
              <FieldRow
                key={field.id}
                field={field}
                onUpdate={updateField}
                onDelete={deleteField}
              />
            ))}
          </div>

          <Button
            onClick={addField}
            variant="outline"
            size="sm"
            className="border-dashed border-gray-300 text-gray-500 hover:border-blue-400 hover:text-blue-600 w-8 h-8 p-0"
          >
            <Plus size={14} />
          </Button>
        </div>

        {/* Type Selection */}
        <div>
          <Label htmlFor="template-type" className="text-sm font-medium text-gray-700 mb-2 block">
            Type
          </Label>
          <Select
            value={reportConfig.type}
            onValueChange={(value: 'single' | 'list') => {
              onReportConfigChange({
                ...reportConfig,
                type: value,
                listKeyName: value === 'single' ? undefined : reportConfig.listKeyName
              });
            }}
          >
            <SelectTrigger id="template-type" className="text-sm max-w-xs">
              <SelectValue placeholder="Select type" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="single">Single object</SelectItem>
              <SelectItem value="list">List of objects</SelectItem>
            </SelectContent>
          </Select>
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
