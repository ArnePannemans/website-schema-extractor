import { DataModel, ReportConfig, Field } from '@/types/schema';

// UI-friendly types to JSON Schema types
function mapFieldTypeToJsonSchema(fieldType: Field['type']) {
  switch (fieldType) {
    case 'Text':
      return { type: 'string' };
    case 'Number':
      return { type: 'number' };
    case 'List of Text':
      return { type: 'array', items: { type: 'string' } };
    case 'List of Numbers':
      return { type: 'array', items: { type: 'number' } };
    default:
      return { type: 'string' }; // Default fallback
  }
}

export function generateJsonSchema(dataModel: DataModel, reportConfig: ReportConfig) {
  const properties: { [key: string]: any } = {};
  const requiredFields: string[] = [];

  dataModel.fields.forEach(field => {
    if (field.name) {
      const schemaType = mapFieldTypeToJsonSchema(field.type);
      properties[field.name] = {
        ...schemaType,
        description: field.description || `Description for ${field.name}`
      };
      requiredFields.push(field.name);
    }
  });

  const listKey = reportConfig.listKeyName || 'items';

  const arrayDefinition: { [key: string]: any } = {
    type: 'array',
    description: `A list of ${dataModel.name} objects.`,
    items: {
      type: 'object',
      properties: properties,
      required: requiredFields
    }
  };

  // If it's a single item report, instruct the model to return a list with at most one item.
  if (reportConfig.type === 'single') {
    arrayDefinition.maxItems = 1;
  }

  return {
    title: dataModel.name || 'User-defined Report',
    description: reportConfig.description || `A list of ${dataModel.name} objects.`,
    type: 'object',
    properties: {
      [listKey]: arrayDefinition
    },
    required: [listKey]
  };
}
