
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

  return (
    <div className="grid grid-cols-12 gap-2 items-center">
      <div className="col-span-3">
        <Input
          placeholder="Field name"
          value={field.name}
          onChange={(e) => onUpdate({ ...field, name: e.target.value })}
          className="text-sm h-8"
        />
      </div>
      
      <div className="col-span-3">
        <Select
          value={field.type}
          onValueChange={(value: Field['type']) => onUpdate({ ...field, type: value })}
        >
          <SelectTrigger className="text-sm h-8">
            <SelectValue placeholder="Type" />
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
          placeholder="Optional description"
          value={field.description || ''}
          onChange={(e) => onUpdate({ ...field, description: e.target.value })}
          className="text-sm h-8"
        />
      </div>
      
      <div className="col-span-1 flex justify-end">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => onDelete(field.id)}
          className="h-6 w-6 p-0 text-gray-400 hover:text-red-500"
        >
          <X size={12} />
        </Button>
      </div>
    </div>
  );
};
