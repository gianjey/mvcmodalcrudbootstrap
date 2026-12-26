using AddressCrudModal.Data;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<DataDb>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("DataDb")));
builder.Services.AddControllersWithViews();

var app = builder.Build();

// Al primo avvio crea il database e la tabella degli indirizzi, se non ci sono.
using (var scope = app.Services.CreateScope())
{
    scope.ServiceProvider.GetRequiredService<DataDb>().Database.EnsureCreated();
}

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Addresses/Failure");
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseStaticFiles();
app.UseRouting();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Addresses}/{action=Index}/{id?}");

app.Run();
