namespace QueryOptimizer.WorkloadRunner.Tests.Configuration;

internal static class RunnerOptionsTests
{
    public static void Run()
    {
        AcceptsGateRecordedMode();
        RejectsUnknownMode();
        CaptureOnlyRequiresOmlxGeneration();
    }

    private static void CaptureOnlyRequiresOmlxGeneration()
    {
        WithRequiredEnvironment("controlled", () =>
        {
            Environment.SetEnvironmentVariable("OMLX_CAPTURE_ONLY", "true");
            Environment.SetEnvironmentVariable("MODEL_PROVIDER", "oMLX");
            var options = RunnerOptions.FromEnvironment();
            TestAssert.Equal("omlx", options.ModelProvider);
            TestAssert.True(options.CaptureOnly, "A mixed-case provider must not bypass capture-only mode.");

            foreach (var (key, value) in new[]
            {
                ("ENABLE_LLM", "false"), ("MODEL_PROVIDER", "ollama"), ("DEFAULT_MODEL", " "),
                ("RUNNER_MODE", "measure-recorded"), ("SEEDED_CANDIDATES_FILE", "seed.json")
            })
            {
                var old = Environment.GetEnvironmentVariable(key);
                try
                {
                    Environment.SetEnvironmentVariable(key, value);
                    RunnerOptions.FromEnvironment();
                }
                catch (InvalidOperationException)
                {
                    continue;
                }
                finally
                {
                    Environment.SetEnvironmentVariable(key, old);
                }

                throw new InvalidOperationException($"Unexpected capture configuration for {key}.");
            }
        });
    }

    private static void AcceptsGateRecordedMode()
    {
        WithRequiredEnvironment("gate-recorded", () =>
        {
            var options = RunnerOptions.FromEnvironment();
            TestAssert.Equal("gate-recorded", options.RunnerMode);
        });
    }

    private static void RejectsUnknownMode()
    {
        WithRequiredEnvironment("not-a-mode", () =>
        {
            var threw = false;
            try
            {
                RunnerOptions.FromEnvironment();
            }
            catch (InvalidOperationException)
            {
                threw = true;
            }

            TestAssert.True(threw, "FromEnvironment should reject an unknown RUNNER_MODE.");
        });
    }

    private static void WithRequiredEnvironment(string runnerMode, Action body)
    {
        var saved = new Dictionary<string, string?>();
        var values = new Dictionary<string, string?>
        {
            ["TARGET_DB_CONNECTION"] = "Host=localhost;Database=tpch",
            ["METADATA_DB_CONNECTION"] = "Host=localhost;Database=optimizer",
            ["WORKLOAD_MANIFEST_FILE"] = "/app/tpch/real-world/recorded-candidates.json",
            ["ENABLE_LLM"] = "true",
            ["DEFAULT_MODEL"] = "test",
            ["MODEL_PROVIDER"] = "ollama",
            ["OMLX_CAPTURE_ONLY"] = "false",
            ["SEEDED_CANDIDATES_FILE"] = null,
            ["RUNNER_MODE"] = runnerMode
        };

        foreach (var pair in values)
        {
            saved[pair.Key] = Environment.GetEnvironmentVariable(pair.Key);
            Environment.SetEnvironmentVariable(pair.Key, pair.Value);
        }

        try
        {
            body();
        }
        finally
        {
            foreach (var pair in saved)
            {
                Environment.SetEnvironmentVariable(pair.Key, pair.Value);
            }
        }
    }
}
