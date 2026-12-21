namespace QueryOptimizer.WorkloadRunner;

internal static class CandidateGenerationMetadata
{
    public static void RequireRecordedResponse(string requestedModel, GenerateCandidatesResponse generation)
    {
        // A saved NO_OPTIMIZATION or a rejected SQL proposal is still a valid model response.
        var runtime = generation.ModelRuntime;
        if (!runtime.LlmEnabled || !runtime.CaptureRecorded ||
            !string.Equals(runtime.RequestedName, requestedModel, StringComparison.Ordinal) ||
            string.IsNullOrWhiteSpace(runtime.Name) || string.IsNullOrWhiteSpace(runtime.PromptHash) ||
            generation.Rejected.Any(r => r.SourceType == "llm" && r.RejectionLayer == 0))
        {
            throw new InvalidOperationException("The rewrite service did not confirm a recorded response for the requested model.");
        }
    }

    public static bool IsRuleCertified(string sourceType, IReadOnlyCollection<string> appliedRules)
    {
        return string.Equals(sourceType, "rule", StringComparison.OrdinalIgnoreCase)
            && appliedRules.Count > 0;
    }
}
