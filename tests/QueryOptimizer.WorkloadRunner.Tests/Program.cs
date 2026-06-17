using QueryOptimizer.WorkloadRunner.Tests.Bandits;
using QueryOptimizer.WorkloadRunner.Tests;
using QueryOptimizer.WorkloadRunner.Tests.Configuration;
using QueryOptimizer.WorkloadRunner.Tests.Promotion;
using QueryOptimizer.WorkloadRunner.Tests.RewriteService;

try
{
    BanditPolicyTests.Run();
    BanditStateUpdaterTests.Run();
    CandidateGenerationMetadataTests.Run();
    CusumDetectorTests.Run();
    MonitoringTransitionsTests.Run();
    BudgetedSelectionTests.Run();
    AdversarialResultDtoTests.Run();
    RunnerOptionsTests.Run();
    Console.WriteLine("QueryOptimizer.WorkloadRunner.Tests: all tests passed.");
    return 0;
}
catch (Exception ex)
{
    Console.Error.WriteLine(ex);
    return 1;
}
