using DocumentAdviser.Api.Controllers;
using DocumentAdviser.Api.Data;
using DocumentAdviser.Core.Entities;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace DocumentAdviser.Tests;

public class AuthControllerTests
{
    private readonly AppDbContext _context;
    private readonly IConfiguration _configuration;

    public AuthControllerTests()
    {
        var options = new DbContextOptionsBuilder<AppDbContext>()
            .UseInMemoryDatabase(databaseName: Guid.NewGuid().ToString())
            .Options;
        _context = new AppDbContext(options);

        var inMemorySettings = new Dictionary<string, string> {
            {"Jwt:Secret", "super-secret-key-for-testing-purposes-only-must-be-long"}
        };
        _configuration = new ConfigurationBuilder()
            .AddInMemoryCollection(inMemorySettings!)
            .Build();
    }

    [Fact]
    public async Task Register_ShouldCreateUser_WhenEmailIsUnique()
    {
        // Arrange
        var controller = new AuthController(_context, _configuration);
        var request = new AuthController.RegisterRequest("test@example.com", "password123");

        // Act
        var result = await controller.Register(request);

        // Assert
        var okResult = Assert.IsType<OkObjectResult>(result);
        var response = Assert.IsType<AuthController.AuthResponse>(okResult.Value);
        Assert.Equal("test@example.com", response.Email);
        Assert.NotNull(response.Token);
        
        var user = await _context.Users.FirstOrDefaultAsync(u => u.Email == "test@example.com");
        Assert.NotNull(user);
    }

    [Fact]
    public async Task Register_ShouldReturnBadRequest_WhenUserExists()
    {
        // Arrange
        var controller = new AuthController(_context, _configuration);
        _context.Users.Add(new User { Email = "existing@example.com", PasswordHash = "pw" });
        await _context.SaveChangesAsync();
        
        var request = new AuthController.RegisterRequest("existing@example.com", "password123");

        // Act
        var result = await controller.Register(request);

        // Assert
        var badRequest = Assert.IsType<BadRequestObjectResult>(result);
        Assert.Equal("User already exists", badRequest.Value);
    }
}
