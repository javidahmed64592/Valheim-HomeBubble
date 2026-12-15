using BepInEx.Configuration;

using Xunit;

namespace HomeBubble.Tests;

public class BubbleConfigTests
{
    private readonly ConfigFile _config = TestEnvironment.NewConfig();

    public BubbleConfigTests()
    {
        BubbleConfig.Bind(_config);
    }

    [Theory]
    [InlineData(1f, 0, 0f)]
    [InlineData(1f, 20, 0.2f)]
    [InlineData(5f, 30, 0.9f)]
    [InlineData(0f, 20, 0f)]
    public void EachUpgradeTakesOffSomeDamageButNeverAll(float perUpgrade, int upgrades, float expected)
    {
        _config["Monsters", "ResistPerUpgrade"].BoxedValue = perUpgrade;

        Assert.Equal(expected, BubbleConfig.Resistance(upgrades), 0.0001f);
    }

    [Fact]
    public void ABoneLastsForItsShareOfDamage()
    {
        Assert.Equal(1f, BubbleConfig.FuelPerDamage * 200f, 0.0001f);

        _config["Monsters", "DamagePerBone"].BoxedValue = 500f;
        Assert.Equal(1f, BubbleConfig.FuelPerDamage * 500f, 0.0001f);
    }
}
