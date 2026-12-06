import type { OptimizationRequest } from "../types/analysis";

interface Props {
  value: OptimizationRequest | null;
  onChange: (value: OptimizationRequest | null) => void;
}

const defaults: OptimizationRequest = {
  settings: {
    cpu_options: [0.5, 1],
    memory_options_mb: [128, 256],
    virtual_users: 20,
    duration_seconds: 10,
    warmup_seconds: 5,
    repetitions: 3,
    p95_threshold_ms: 200,
    failure_rate_threshold: 1,
    minimum_throughput_rps: 15,
  },
  pricing: {
    cpu_hourly_rate: 0.04,
    memory_gib_hourly_rate: 0.005,
    fixed_hourly_cost: 0,
    monthly_hours: 730,
  },
};

export default function OptimizationSettings({
  value,
  onChange,
}: Props) {
  const toggleOption = (
    key: "cpu_options" | "memory_options_mb",
    option: number
  ) => {
    if (!value) return;

    const current = value.settings[key];

    const next = current.includes(option)
      ? current.filter((item) => item !== option)
      : [...current, option].sort((a, b) => a - b);

    if (!next.length) return;

    onChange({
      ...value,
      settings: {
        ...value.settings,
        [key]: next,
      },
    });
  };

  return (
    <section className="optimization-panel">
      <label className="optimization-toggle">
        <input
          type="checkbox"
          checked={value !== null}
          onChange={(event) =>
            onChange(event.target.checked ? defaults : null)
          }
        />
        Enable automatic infrastructure right-sizing
      </label>

      {value && (
        <>
          <p className="optimization-note">
            Test resource configurations and estimate
            infrastructure costs.
          </p>

          <h4>CPU configurations</h4>

          <div className="optimization-options">
            {[0.25, 0.5, 1, 2].map((cpu) => (
              <label key={cpu}>
                <input
                  type="checkbox"
                  checked={value.settings.cpu_options.includes(cpu)}
                  onChange={() => toggleOption("cpu_options", cpu)}
                />
                {cpu} vCPU
              </label>
            ))}
          </div>

          <h4>Memory configurations</h4>

          <div className="optimization-options">
            {[128, 256, 512, 1024].map((memory) => (
              <label key={memory}>
                <input
                  type="checkbox"
                  checked={value.settings.memory_options_mb.includes(memory)}
                  onChange={() =>
                    toggleOption("memory_options_mb", memory)
                  }
                />
                {memory} MiB
              </label>
            ))}
          </div>

          <div className="optimization-pricing">
            <label>
              CPU price ($/vCPU/hour)
              <input
                type="number"
                min="0"
                step="0.0001"
                required
                value={value.pricing.cpu_hourly_rate}
                onChange={(event) =>
                  onChange({
                    ...value,
                    pricing: {
                      ...value.pricing,
                      cpu_hourly_rate: Number(event.target.value),
                    },
                  })
                }
              />
            </label>

            <label>
              Memory price ($/GiB/hour)
              <input
                type="number"
                min="0"
                step="0.0001"
                required
                value={value.pricing.memory_gib_hourly_rate}
                onChange={(event) =>
                  onChange({
                    ...value,
                    pricing: {
                      ...value.pricing,
                      memory_gib_hourly_rate: Number(event.target.value),
                    },
                  })
                }
              />
            </label>
          </div>

          <p className="optimization-note">
            Profiles: {
              value.settings.cpu_options.length *
              value.settings.memory_options_mb.length
            }
            {" | "}
            Pricing: user-provided estimates.
            Capacity testing adds execution time.
          </p>
        </>
      )}
    </section>
  );
}
