import { useCallback, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Camera, ImagePlus, Upload, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface UploadZoneProps {
  onImageSelected: (file: File, previewUrl: string) => void;
  previewUrl?: string | null;
  onClear?: () => void;
  accept?: string;
  hint?: string;
  className?: string;
}

export function UploadZone({
  onImageSelected,
  previewUrl,
  onClear,
  accept = "image/*",
  hint,
  className,
}: UploadZoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const cameraRef = useRef<HTMLInputElement>(null);
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFile = useCallback(
    (file: File | undefined) => {
      if (!file) return;
      if (!file.type.startsWith("image/")) {
        setError("That file is not an image. Please upload a photo of a leaf or pest trap.");
        return;
      }
      if (file.size > 12 * 1024 * 1024) {
        setError("Image is larger than 12 MB. Please upload a smaller photo.");
        return;
      }
      setError(null);
      onImageSelected(file, URL.createObjectURL(file));
    },
    [onImageSelected]
  );

  return (
    <div className={className}>
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        className="sr-only"
        aria-label="Upload crop image"
        onChange={(e) => handleFile(e.target.files?.[0])}
      />
      <input
        ref={cameraRef}
        type="file"
        accept="image/*"
        capture="environment"
        className="sr-only"
        aria-label="Capture with camera"
        onChange={(e) => handleFile(e.target.files?.[0])}
      />

      <AnimatePresence mode="wait">
        {previewUrl ? (
          <motion.div
            key="preview"
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0 }}
            className="relative overflow-hidden rounded-lg border border-line"
          >
            <img
              src={previewUrl}
              alt="Uploaded crop preview"
              className="h-64 w-full object-cover sm:h-80"
            />
            {onClear && (
              <Button
                variant="outline"
                size="icon"
                className="absolute right-2 top-2 bg-surface/90"
                onClick={onClear}
                aria-label="Remove image"
              >
                <X className="h-4 w-4" />
              </Button>
            )}
          </motion.div>
        ) : (
          <motion.div
            key="drop"
            role="button"
            tabIndex={0}
            aria-label="Drag and drop an image or press Enter to browse"
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
            }}
            onClick={() => inputRef.current?.click()}
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragOver(false);
              handleFile(e.dataTransfer.files?.[0]);
            }}
            className={cn(
              "flex cursor-pointer flex-col items-center justify-center gap-3 rounded-lg border-2 border-dashed px-6 py-14 text-center transition-colors",
              dragOver
                ? "border-leaf-500 bg-leaf-50"
                : "border-line-strong bg-leaf-50/30 hover:border-leaf-400 hover:bg-leaf-50"
            )}
            whileHover={{ scale: 1.005 }}
          >
            <motion.span
              className="flex h-12 w-12 items-center justify-center rounded-full bg-leaf-100 text-leaf-700"
              animate={{ y: [0, -4, 0] }}
              transition={{ duration: 2.6, repeat: Infinity, ease: "easeInOut" }}
            >
              <ImagePlus className="h-5 w-5" aria-hidden="true" />
            </motion.span>
            <div>
              <p className="text-sm font-medium text-ink">Drag an image here, or click to browse</p>
              <p className="mt-1 text-xs text-ink-muted">
                {hint ?? "Clear, close-up photos in daylight give the best results"}
              </p>
            </div>
            <div className="mt-1 flex flex-wrap justify-center gap-2" onClick={(e) => e.stopPropagation()}>
              <Button variant="outline" size="sm" onClick={() => inputRef.current?.click()}>
                <Upload className="h-4 w-4" /> Upload
              </Button>
              <Button variant="secondary" size="sm" onClick={() => cameraRef.current?.click()}>
                <Camera className="h-4 w-4" /> Use Camera
              </Button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {error && (
        <p role="alert" className="mt-2 text-sm text-red-subtle">
          {error}
        </p>
      )}
    </div>
  );
}
