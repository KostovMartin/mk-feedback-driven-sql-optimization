using System.Reflection;
using System.Text.Json;

namespace QueryOptimizer.WorkloadRunner.Tests;

internal static class CandidateGenerationMetadataTests
{
    public static void Run()
    {
        RuleCertificationRequiresRuleSourceAndAppliedRules();
        CaptureRequiresAnAcknowledgedModelResponse();
    }

    private static void CaptureRequiresAnAcknowledgedModelResponse()
    {
        static GenerateCandidatesResponse Response(
            bool enabled = true, bool recorded = true, string model = "test", string? hash = "digest",
            int? rejection = null, string? server = "alias")
            => new()
            {
                ModelRuntime = new ModelRuntimeDto
                {
                    LlmEnabled = enabled, CaptureRecorded = recorded, RequestedName = model, Name = server, PromptHash = hash
                },
                Rejected = rejection is null ? [] : [new RejectedCandidateDto { SourceType = "llm", RejectionLayer = rejection.Value }]
            };

        var noOptimization = JsonSerializer.Deserialize<GenerateCandidatesResponse>("""
            {"model_runtime":{"llm_enabled":true,"capture_recorded":true,
             "requested_name":"test","name":"server-alias","prompt_hash":"digest"}}
            """);
        CandidateGenerationMetadata.RequireRecordedResponse("test", noOptimization!);
        CandidateGenerationMetadata.RequireRecordedResponse("test", Response(rejection: 1));
        foreach (var invalid in new[]
        {
            new GenerateCandidatesResponse(), Response(enabled: false), Response(recorded: false),
            Response(model: "different"), Response(server: null), Response(hash: null), Response(rejection: 0)
        })
        {
            try
            {
                CandidateGenerationMetadata.RequireRecordedResponse("test", invalid);
            }
            catch (InvalidOperationException)
            {
                continue;
            }

            throw new InvalidOperationException("Invalid generation counted as a capture.");
        }
    }

    private static void RuleCertificationRequiresRuleSourceAndAppliedRules()
    {
        var method = LoadRuleCertifiedMethod();

        TestAssert.Equal(true, Invoke(method, "rule", ["count_gt_zero_to_exists"]));
        TestAssert.Equal(false, Invoke(method, "rule", []));
        TestAssert.Equal(false, Invoke(method, "llm", []));
        TestAssert.Equal(false, Invoke(method, "llm", ["count_gt_zero_to_exists"]));
    }

    private static MethodInfo LoadRuleCertifiedMethod()
    {
        var type = Type.GetType(
            "QueryOptimizer.WorkloadRunner.CandidateGenerationMetadata, QueryOptimizer.WorkloadRunner");
        TestAssert.NotNull(type);

        var method = type!.GetMethod(
            "IsRuleCertified",
            BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        TestAssert.NotNull(method);

        return method!;
    }

    private static bool Invoke(MethodInfo method, string sourceType, string[] appliedRules)
    {
        return (bool)method.Invoke(null, [sourceType, appliedRules])!;
    }
}
