using System.Text.Json;

namespace QueryOptimizer.WorkloadRunner.Tests.RewriteService;

internal static class AdversarialResultDtoTests
{
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web)
    {
        PropertyNameCaseInsensitive = true
    };

    public static void Run()
    {
        DeserializesProvenNeqResult();
    }

    private static void DeserializesProvenNeqResult()
    {
        const string json =
            "{\"attempted\":true,\"status\":\"PROVEN_NEQ\",\"supported_fragment\":true," +
            "\"instances_tried\":4,\"valid_instances\":3,\"witness\":{\"x\":1},\"elapsed_ms\":12.5}";

        var result = JsonSerializer.Deserialize<AdversarialResultDto>(json, JsonOptions);

        TestAssert.NotNull(result);
        TestAssert.True(result!.Attempted, "Attempted should be true.");
        TestAssert.Equal("PROVEN_NEQ", result.Status);
        TestAssert.True(result.SupportedFragment, "SupportedFragment should be true.");
        TestAssert.Equal(4, result.InstancesTried);
        TestAssert.Equal(3, result.ValidInstances);
        TestAssert.True(result.Witness.GetRawText().Contains("x"), "Witness should contain 'x'.");
        TestAssert.True(result.ElapsedMs.HasValue, "ElapsedMs should have a value.");
    }
}
