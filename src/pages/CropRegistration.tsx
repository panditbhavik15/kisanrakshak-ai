import { useState } from "react";
import { Link } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";
import { CheckCircle2, Loader2, LocateFixed, MapPin } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { PageHeader } from "@/components/shared/Headers";
import { useI18n } from "@/i18n/LanguageContext";
import {
  CROP_OPTIONS,
  CROP_STAGES,
  IRRIGATION_TYPES,
  SOIL_TYPES,
  VARIETY_OPTIONS,
} from "@/data/mock";

const schema = z.object({
  farmerName: z.string().min(2, "Enter the farmer's full name"),
  crop: z.string().min(1, "Select a crop"),
  variety: z.string().min(1, "Select a variety"),
  village: z.string().min(2, "Enter the village or town"),
  district: z.string().min(2, "Enter the district"),
  latitude: z.coerce.number({ message: "Enter a valid latitude" }).min(-90, "Latitude must be between -90 and 90").max(90, "Latitude must be between -90 and 90"),
  longitude: z.coerce.number({ message: "Enter a valid longitude" }).min(-180, "Longitude must be between -180 and 180").max(180, "Longitude must be between -180 and 180"),
  sowingDate: z.string().min(1, "Select the sowing date"),
  cropStage: z.string().min(1, "Select the current crop stage"),
  farmSize: z.coerce.number({ message: "Enter the farm size" }).positive("Farm size must be greater than 0").max(500, "Farm size looks too large — check the value"),
  soilType: z.string().min(1, "Select the soil type"),
  irrigationType: z.string().min(1, "Select the irrigation type"),
});

type FormInput = z.input<typeof schema>;
type FormValues = z.output<typeof schema>;

const inputClass =
  "border-line-strong focus-visible:ring-leaf-500/30 focus-visible:border-leaf-500";

function FieldError({ message }: { message?: string }) {
  if (!message) return null;
  return (
    <p role="alert" className="mt-1 text-xs text-red-subtle">
      {message}
    </p>
  );
}

export default function CropRegistration() {
  const { t } = useI18n();
  const [submitted, setSubmitted] = useState<FormValues | null>(null);
  const [locating, setLocating] = useState(false);
  const [locError, setLocError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<FormInput, unknown, FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      village: "Pimpalgaon Baswant",
      district: "Nashik",
      latitude: 19.9975,
      longitude: 73.8496,
      farmSize: 4.2,
    },
  });

  const selectedCrop = watch("crop");
  const varieties = selectedCrop ? VARIETY_OPTIONS[selectedCrop] ?? ["Local"] : [];

  const onSubmit = async (values: FormValues) => {
    await new Promise((r) => setTimeout(r, 900));
    setSubmitted(values);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const useMyLocation = () => {
    setLocError(null);
    if (!navigator.geolocation) {
      setLocError("Geolocation is not supported on this device. Enter coordinates manually.");
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setValue("latitude", Number(pos.coords.latitude.toFixed(4)), { shouldValidate: true });
        setValue("longitude", Number(pos.coords.longitude.toFixed(4)), { shouldValidate: true });
        setLocating(false);
      },
      () => {
        setLocating(false);
        setLocError("Could not read your location. Enter coordinates manually or try again.");
      },
      { timeout: 8000 }
    );
  };

  return (
    <div>
      <PageHeader title={t("nav.register")} subtitle={t("page.register.sub")} />

      <AnimatePresence mode="wait">
        {submitted ? (
          <motion.div
            key="success"
            initial={{ opacity: 0, scale: 0.98 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0 }}
          >
            <Card className="mx-auto max-w-xl border-leaf-200 bg-green-wash/40 p-8 text-center">
              <motion.span
                className="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-green-wash text-green-subtle"
                initial={{ scale: 0.6, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ type: "spring", stiffness: 260, damping: 18 }}
              >
                <CheckCircle2 className="h-7 w-7" />
              </motion.span>
              <h2 className="mt-4 font-display text-xl font-semibold text-ink">Farm registered</h2>
              <p className="mt-2 text-sm text-ink-muted">
                {submitted.crop} ({submitted.variety}) · {submitted.farmSize} acres ·{" "}
                {submitted.village}, {submitted.district}
              </p>
              <p className="mt-1 text-xs text-ink-muted">
                Sown {submitted.sowingDate} · {submitted.cropStage} · {submitted.soilType} ·{" "}
                {submitted.irrigationType} irrigation
              </p>
              <div className="mt-6 flex flex-wrap justify-center gap-3">
                <Button asChild>
                  <Link to="/dashboard">{t("common.viewDashboard")}</Link>
                </Button>
                <Button variant="outline" onClick={() => setSubmitted(null)}>
                  Register another farm
                </Button>
              </div>
            </Card>
          </motion.div>
        ) : (
          <motion.form
            key="form"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onSubmit={handleSubmit(onSubmit)}
            noValidate
            className="mx-auto max-w-3xl space-y-5"
          >
            <Card>
              <CardHeader>
                <CardTitle>Farmer & crop details</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-4 sm:grid-cols-2">
                <div className="sm:col-span-2">
                  <Label htmlFor="farmerName">Farmer name</Label>
                  <Input
                    id="farmerName"
                    className={inputClass}
                    placeholder="e.g. Ramesh Patil"
                    autoComplete="name"
                    aria-invalid={!!errors.farmerName}
                    {...register("farmerName")}
                  />
                  <FieldError message={errors.farmerName?.message} />
                </div>
                <div>
                  <Label htmlFor="crop">Crop</Label>
                  <Select
                    onValueChange={(v) => {
                      setValue("crop", v, { shouldValidate: true });
                      setValue("variety", "", { shouldValidate: false });
                    }}
                  >
                    <SelectTrigger id="crop" className={inputClass} aria-invalid={!!errors.crop}>
                      <SelectValue placeholder="Select crop" />
                    </SelectTrigger>
                    <SelectContent>
                      {CROP_OPTIONS.map((c) => (
                        <SelectItem key={c.value} value={c.value}>
                          {c.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError message={errors.crop?.message} />
                </div>
                <div>
                  <Label htmlFor="variety">Variety</Label>
                  <Select onValueChange={(v) => setValue("variety", v, { shouldValidate: true })}>
                    <SelectTrigger
                      id="variety"
                      className={inputClass}
                      disabled={!selectedCrop}
                      aria-invalid={!!errors.variety}
                    >
                      <SelectValue placeholder={selectedCrop ? "Select variety" : "Select a crop first"} />
                    </SelectTrigger>
                    <SelectContent>
                      {varieties.map((v) => (
                        <SelectItem key={v} value={v}>
                          {v}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError message={errors.variety?.message} />
                </div>
                <div>
                  <Label htmlFor="sowingDate">Sowing date</Label>
                  <Input
                    id="sowingDate"
                    type="date"
                    className={inputClass}
                    aria-invalid={!!errors.sowingDate}
                    {...register("sowingDate")}
                  />
                  <FieldError message={errors.sowingDate?.message} />
                </div>
                <div>
                  <Label htmlFor="cropStage">Crop stage</Label>
                  <Select onValueChange={(v) => setValue("cropStage", v, { shouldValidate: true })}>
                    <SelectTrigger id="cropStage" className={inputClass} aria-invalid={!!errors.cropStage}>
                      <SelectValue placeholder="Select stage" />
                    </SelectTrigger>
                    <SelectContent>
                      {CROP_STAGES.map((s) => (
                        <SelectItem key={s} value={s}>
                          {s}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError message={errors.cropStage?.message} />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MapPin className="h-4 w-4 text-leaf-600" /> Farm location
                </CardTitle>
              </CardHeader>
              <CardContent className="grid gap-4 sm:grid-cols-2">
                <div>
                  <Label htmlFor="village">Village / Town</Label>
                  <Input id="village" className={inputClass} aria-invalid={!!errors.village} {...register("village")} />
                  <FieldError message={errors.village?.message} />
                </div>
                <div>
                  <Label htmlFor="district">District</Label>
                  <Input id="district" className={inputClass} aria-invalid={!!errors.district} {...register("district")} />
                  <FieldError message={errors.district?.message} />
                </div>
                <div>
                  <Label htmlFor="latitude">GPS latitude</Label>
                  <Input id="latitude" type="number" step="0.0001" className={inputClass} aria-invalid={!!errors.latitude} {...register("latitude")} />
                  <FieldError message={errors.latitude?.message} />
                </div>
                <div>
                  <Label htmlFor="longitude">GPS longitude</Label>
                  <Input id="longitude" type="number" step="0.0001" className={inputClass} aria-invalid={!!errors.longitude} {...register("longitude")} />
                  <FieldError message={errors.longitude?.message} />
                </div>
                <div className="sm:col-span-2">
                  <Button type="button" variant="outline" size="sm" onClick={useMyLocation} disabled={locating}>
                    {locating ? <Loader2 className="h-4 w-4 animate-spin" /> : <LocateFixed className="h-4 w-4" />}
                    {locating ? "Locating…" : "Use my current location"}
                  </Button>
                  {locError && (
                    <p role="alert" className="mt-2 text-xs text-amber-subtle">
                      {locError}
                    </p>
                  )}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Farm profile</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-4 sm:grid-cols-3">
                <div>
                  <Label htmlFor="farmSize">Farm size (acres)</Label>
                  <Input id="farmSize" type="number" step="0.1" min="0" className={inputClass} aria-invalid={!!errors.farmSize} {...register("farmSize")} />
                  <FieldError message={errors.farmSize?.message} />
                </div>
                <div>
                  <Label htmlFor="soilType">Soil type</Label>
                  <Select onValueChange={(v) => setValue("soilType", v, { shouldValidate: true })}>
                    <SelectTrigger id="soilType" className={inputClass} aria-invalid={!!errors.soilType}>
                      <SelectValue placeholder="Select soil" />
                    </SelectTrigger>
                    <SelectContent>
                      {SOIL_TYPES.map((s) => (
                        <SelectItem key={s} value={s}>
                          {s}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError message={errors.soilType?.message} />
                </div>
                <div>
                  <Label htmlFor="irrigationType">Irrigation type</Label>
                  <Select onValueChange={(v) => setValue("irrigationType", v, { shouldValidate: true })}>
                    <SelectTrigger id="irrigationType" className={inputClass} aria-invalid={!!errors.irrigationType}>
                      <SelectValue placeholder="Select irrigation" />
                    </SelectTrigger>
                    <SelectContent>
                      {IRRIGATION_TYPES.map((s) => (
                        <SelectItem key={s} value={s}>
                          {s}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FieldError message={errors.irrigationType?.message} />
                </div>
              </CardContent>
            </Card>

            <div className="flex justify-end gap-3 pb-8">
              <Button type="button" variant="ghost" asChild>
                <Link to="/dashboard">Cancel</Link>
              </Button>
              <Button type="submit" size="lg" disabled={isSubmitting}>
                {isSubmitting && <Loader2 className="h-4 w-4 animate-spin" />}
                Register farm
              </Button>
            </div>
          </motion.form>
        )}
      </AnimatePresence>
    </div>
  );
}
