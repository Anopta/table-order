import { useState } from "react";
import apiClient from "@/api/client";

interface Props {
  storeId: number;
  currentUrl: string;
  onUpload: (url: string) => void;
}

export default function ImageUploader({ storeId, currentUrl, onUpload }: Props) {
  const [uploading, setUploading] = useState(false);

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);

      const { data } = await apiClient.post(
        `/stores/${storeId}/menu/upload`,
        formData,
        { headers: { "Content-Type": "multipart/form-data" } }
      );

      onUpload(data.image_url);
    } catch {
      alert("Image upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-2" data-testid="image-uploader">
      <label className="block text-sm font-medium text-gray-700">Image</label>
      <div className="flex items-center gap-3">
        {currentUrl && (
          <img src={currentUrl} alt="Preview" className="w-16 h-16 rounded object-cover" />
        )}
        <label className="cursor-pointer px-4 py-2 border border-gray-300 rounded-lg text-sm hover:bg-gray-50 min-h-[44px] flex items-center">
          {uploading ? "Uploading..." : "Choose Image"}
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handleFileSelect}
            className="hidden"
            disabled={uploading}
            data-testid="image-file-input"
          />
        </label>
      </div>
    </div>
  );
}
