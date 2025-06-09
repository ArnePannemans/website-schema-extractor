import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { Plus, X } from 'lucide-react';

interface UrlInputProps {
  urls: string[];
  onUrlsChange: (urls: string[]) => void;
}

export const UrlInput = ({ urls, onUrlsChange }: UrlInputProps) => {
  const addUrl = () => {
    onUrlsChange([...urls, '']);
  };

  const updateUrl = (index: number, value: string) => {
    const newUrls = [...urls];
    newUrls[index] = value;
    onUrlsChange(newUrls);
  };

  const removeUrl = (index: number) => {
    if (urls.length > 1) {
      const newUrls = urls.filter((_, i) => i !== index);
      onUrlsChange(newUrls);
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center font-semibold text-xs">
          1
        </div>
        <h2 className="text-lg font-semibold text-gray-900">Add Website URLs</h2>
      </div>

      <div className="space-y-3">
        {urls.map((url, index) => (
          <div key={index} className="flex items-center gap-2">
            <div className="flex-1">
              <Input
                type="url"
                placeholder="https://example.com/jobs"
                value={url}
                onChange={(e) => updateUrl(index, e.target.value)}
                className="text-base"
              />
            </div>
            {urls.length > 1 && (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => removeUrl(index)}
                className="h-10 w-10 p-0 text-gray-400 hover:text-red-500"
              >
                <X size={16} />
              </Button>
            )}
          </div>
        ))}

        <Button
          onClick={addUrl}
          variant="outline"
          size="sm"
          className="border-dashed border-gray-300 text-gray-500 hover:border-blue-400 hover:text-blue-600 w-8 h-8 p-0"
        >
          <Plus size={14} />
        </Button>
      </div>
    </div>
  );
};
