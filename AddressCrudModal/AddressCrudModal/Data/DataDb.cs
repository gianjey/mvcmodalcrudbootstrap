using AddressCrudModal.Models;
using Microsoft.EntityFrameworkCore;

namespace AddressCrudModal.Data;

public class DataDb(DbContextOptions<DataDb> options) : DbContext(options)
{
    public DbSet<Address> Addresses => Set<Address>();
}
