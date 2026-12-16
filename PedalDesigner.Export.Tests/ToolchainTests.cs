using Xunit;

namespace PedalDesigner.Export.Tests;

/// <summary>The Windows generator choice (plan/PLAN.md S-010 action 3). The texts are the shapes of vswhere's and cmake's output: the
/// generator lines are those <c>cmake --help</c> prints ("* Visual Studio 17 2022 = Generates Visual Studio 2022 project files."), cut
/// down to the lines that matter; the Visual Studio 18 line is the one CMake 4.2 documents for Visual Studio 2026.</summary>
public class ToolchainTests
{
    private const string HelpWithVisualStudio17 =
        "Generators\n\nThe following generators are available on this platform (* marks default generator):\n\n" +
        "  Visual Studio 16 2019        = Deprecated.  Generates Visual Studio 2019 project files.\n" +
        "* Visual Studio 17 2022        = Generates Visual Studio 2022 project files.\n" +
        "  Ninja                        = Generates build.ninja files.\n";

    private const string HelpWithVisualStudio18 =
        "Generators\n\nThe following generators are available on this platform (* marks default generator):\n\n" +
        "* Visual Studio 18 2026        = Generates Visual Studio 2026 project files.\n" +
        "  Visual Studio 17 2022        = Generates Visual Studio 2022 project files.\n" +
        "  Ninja                        = Generates build.ninja files.\n";

    [Fact]
    public void Visual_Studio_17_gets_its_2022_generator_for_x64()
    {
        Assert.Equal(new[] { "-G", "Visual Studio 17 2022", "-A", "x64" }, Toolchain.ChooseVisualStudioGenerator(HelpWithVisualStudio17, 17));
    }

    [Fact]
    public void Visual_Studio_18_gets_its_own_generator_not_the_older_one()
    {
        Assert.Equal(new[] { "-G", "Visual Studio 18 2026", "-A", "x64" }, Toolchain.ChooseVisualStudioGenerator(HelpWithVisualStudio18, 18));
    }

    [Fact]
    public void A_cmake_that_lists_no_generator_for_the_found_version_gives_none()
    {
        Assert.Null(Toolchain.ChooseVisualStudioGenerator(HelpWithVisualStudio17, 18));
    }

    [Theory]
    [InlineData("C:\\Program Files\\Microsoft Visual Studio\\2022\\Enterprise\r\n", "C:\\Program Files\\Microsoft Visual Studio\\2022\\Enterprise")]
    [InlineData("\r\nC:\\VS\\2026\\Community\r\nC:\\VS\\2022\\BuildTools\r\n", "C:\\VS\\2026\\Community")]
    [InlineData("", null)]
    public void The_installation_path_is_vswhere_s_first_line(string output, string? expected)
    {
        Assert.Equal(expected, Toolchain.FirstInstallationPath(output));
    }

    [Fact]
    public void A_missing_program_is_not_found_on_an_empty_path()
    {
        Assert.Null(Toolchain.FindOnPath("cmake", ""));
    }

    [Theory]
    [InlineData(0, 300, 164)]
    [InlineData(1, 300, 164)]
    [InlineData(6, 620, 164)]
    [InlineData(7, 620, 284)]
    public void The_editor_is_at_least_300_by_120_and_grows_by_rows_of_six(int controls, int width, int height)
    {
        Assert.Equal((width, height), ProjectFiles.EditorSize(controls));
    }
}
