using System.ComponentModel.DataAnnotations;

namespace AddressCrudModal.Models;

public class Address
{
    public int Id { get; set; }

    [Display(Name = "First Name")]
    [Required]
    [StringLength(255, MinimumLength = 3)]
    public string Name { get; set; } = string.Empty;

    [Display(Name = "Last Name")]
    [Required]
    [StringLength(255, MinimumLength = 3)]
    public string Surname { get; set; } = string.Empty;

    [Required]
    [StringLength(255, MinimumLength = 3)]
    public string City { get; set; } = string.Empty;

    [Display(Name = "Street Address")]
    public string? Street { get; set; }

    [Phone]
    public string? Phone { get; set; }
}
