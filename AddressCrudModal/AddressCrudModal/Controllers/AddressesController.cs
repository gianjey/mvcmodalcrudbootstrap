using AddressCrudModal.Data;
using AddressCrudModal.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace AddressCrudModal.Controllers;

public class AddressesController(DataDb db) : Controller
{
    // GET: Addresses
    public async Task<IActionResult> Index()
    {
        return View("Index", await db.Addresses.AsNoTracking().ToListAsync());
    }

    // GET: Addresses/IndexList - solo la tabella, ricaricata dopo ogni salvataggio
    public async Task<IActionResult> IndexList()
    {
        return PartialView("IndexPartial", await db.Addresses.AsNoTracking().ToListAsync());
    }

    // GET: Addresses/Details/5
    public Task<IActionResult> Details(int? id) => AddressPartial(id, "DetailsPartial");

    // GET: Addresses/Create
    public IActionResult Create()
    {
        return PartialView("CreatePartial");
    }

    // POST: Addresses/Create
    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Create([Bind("Name,Surname,City,Street,Phone")] Address address)
    {
        if (!ModelState.IsValid)
        {
            return PartialView("CreatePartial", address);
        }

        db.Addresses.Add(address);
        return await SaveAsync();
    }

    // GET: Addresses/Edit/5
    public Task<IActionResult> Edit(int? id) => AddressPartial(id, "EditPartial");

    // POST: Addresses/Edit/5
    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit([Bind("Id,Name,Surname,City,Street,Phone")] Address address)
    {
        if (!ModelState.IsValid)
        {
            return PartialView("EditPartial", address);
        }

        db.Addresses.Update(address);
        return await SaveAsync();
    }

    // GET: Addresses/Delete/5
    public Task<IActionResult> Delete(int? id) => AddressPartial(id, "DeletePartial");

    // POST: Addresses/Delete/5
    [HttpPost, ActionName("Delete")]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> DeleteConfirmed(int id)
    {
        var address = await db.Addresses.FindAsync(id);
        if (address == null)
        {
            return SaveError("The address no longer exists.");
        }

        db.Addresses.Remove(address);
        return await SaveAsync();
    }

    // GET: Addresses/Error - contenuto della finestra quando il salvataggio non riesce
    public IActionResult Error()
    {
        return PartialView("ErrorPartial");
    }

    // Pagina mostrata per gli errori non gestiti fuori dall'ambiente di sviluppo
    [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
    public IActionResult Failure()
    {
        return View("Error");
    }

    private async Task<IActionResult> AddressPartial(int? id, string view)
    {
        if (id == null)
        {
            return BadRequest();
        }

        var address = await db.Addresses.FindAsync(id);
        if (address == null)
        {
            return NotFound();
        }

        return PartialView(view, address);
    }

    // Salva e risponde in JSON: la pagina chiude la finestra e ricarica la tabella,
    // oppure mostra nella finestra il messaggio di errore.
    private async Task<IActionResult> SaveAsync()
    {
        try
        {
            await db.SaveChangesAsync();
        }
        catch (DbUpdateConcurrencyException)
        {
            return SaveError("The address no longer exists.");
        }
        catch (DbUpdateException ex)
        {
            return SaveError(ex.GetBaseException().Message);
        }

        return Json(new { success = true, url = Url.Action(nameof(IndexList)) });
    }

    private JsonResult SaveError(string message)
    {
        return Json(new { success = false, url = Url.Action(nameof(Error)), error = message });
    }
}
