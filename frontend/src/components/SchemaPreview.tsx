
import { SchemaDefinition } from '@/types/schema';

interface SchemaPreviewProps {
  schema: SchemaDefinition | null;
}

export const SchemaPreview = ({ schema }: SchemaPreviewProps) => {
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">JSON Schema Preview</h3>
      
      {schema ? (
        <div className="bg-gray-50 rounded-md p-4 border border-gray-200">
          <pre className="text-sm text-gray-700 overflow-auto max-h-64">
            {JSON.stringify(schema, null, 2)}
          </pre>
        </div>
      ) : (
        <div className="bg-gray-50 rounded-md p-8 border border-gray-200 text-center">
          <p className="text-gray-500 text-sm">
            Complete the data model and report configuration to see the generated schema
          </p>
        </div>
      )}
    </div>
  );
};
