namespace QueryOptimizer.WorkloadRunner.Tests.Configuration;

internal static class RunnerOptionsTests
{
    public static void Run()
    {
        AcceptsGateRecordedMode();
        RejectsUnknownMode();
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
