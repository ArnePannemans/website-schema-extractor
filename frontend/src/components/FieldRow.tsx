import { Field } from '@/types/schema';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Button } from '@/components/ui/button';
import { X } from 'lucide-react';

interface FieldRowProps {
  field: Field;
  onUpdate: (field: Field) => void;
  onDelete: (fieldId: string) => void;
}

export const FieldRow = ({ field, onUpdate, onDelete }: FieldRowProps) => {
  const fieldTypes = ['Text', 'Number', 'List of Text', 'List of Numbers'] as const;

  // Sanitize field name by replacing spaces with underscores and removing special characters
  const sanitizeFieldName = (name: string): string => {
    return name.replace(/\s+/g, '_').replace(/[^a-zA-Z0-9_]/g, '');
  };

  return (
    <div className="grid grid-cols-12 gap-2 items-center p-2 rounded-md hover:bg-gray-50 transition-colors">
      <div className="col-span-3">
        <Input
          placeholder="field_name"
          value={field.name}
          onChange={(e) => onUpdate({ ...field, name: sanitizeFieldName(e.target.value) })}
          className="text-sm h-9"
        />
      </div>

      <div className="col-span-3">
        <Select
          value={field.type}
          onValueChange={(value: Field['type']) => onUpdate({ ...field, type: value })}
        >
          <SelectTrigger className="text-sm h-9">
            <SelectValue placeholder="Select type" />
          </SelectTrigger>
          <SelectContent>
            {fieldTypes.map((type) => (
              <SelectItem key={type} value={type}>
                {type}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="col-span-5">
        <Input
          placeholder="Describe what this field captures (optional)"
          value={field.description || ''}
          onChange={(e) => onUpdate({ ...field, description: e.target.value })}
          className="text-sm h-9"
        />
      </div>

      <div className="col-span-1 flex justify-end">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onDelete(field.id)}
          className="h-8 w-8 p-0 text-gray-400 hover:text-red-500 hover:bg-red-50"
          title="Remove field"
        >
          <X size={14} />
        </Button>
      </div>
    </div>
  );
};
