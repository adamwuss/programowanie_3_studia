using Programowanie_3_studia.Projekt6_Tlumacz.Model;
using Programowanie_3_studia.Projekt6_Tlumacz.Zdarzenia;

namespace Programowanie_3_studia.Projekt6_Tlumacz.Uslugi;

/// <summary>
/// Tłumaczy zlecenia słowo w słowo (1:1, bez gramatyki).
/// O słowie spoza słownika powiadamia klasę nadrzędną zdarzeniem <see cref="NieznaneSlowo"/>.
/// </summary>
public class Tlumacz
{
    private readonly Slownik slownik;

    public event EventHandler<NieznaneSlowoEventArgs>? NieznaneSlowo;

    public Tlumacz(Slownik slownik)
    {
        this.slownik = slownik ?? throw new ArgumentNullException(nameof(slownik));
    }

    /// <returns>true, gdy wszystkie słowa przetłumaczono; false, gdy wystąpiło słowo spoza słownika.</returns>
    public bool Przetlumacz(Zlecenie zlecenie)
    {
        ArgumentNullException.ThrowIfNull(zlecenie);

        var oryginal = zlecenie.Oryginal;
        var slowa = oryginal.PodzielNaSlowa();
        var wynik = new List<string>(slowa.Length);
        var sukces = true;

        // przechodzimy cały tekst, żeby zgłosić WSZYSTKIE nieznane słowa, a nie tylko pierwsze
        for (var i = 0; i < slowa.Length; i++)
        {
            if (slownik.Zawiera(slowa[i]))
            {
                wynik.Add(slownik.Tlumacz(slowa[i]));
            }
            else
            {
                sukces = false;
                OnNieznaneSlowo(new NieznaneSlowoEventArgs(slowa[i], i, oryginal.NazwaPliku));
            }
        }

        if (sukces)
            zlecenie.ZapiszTlumaczenie(new Tekst(string.Join(' ', wynik), NazwaPlikuTlumaczenia(oryginal.NazwaPliku)));
        else
            zlecenie.OznaczBlad();

        return sukces;
    }

    protected virtual void OnNieznaneSlowo(NieznaneSlowoEventArgs e) => NieznaneSlowo?.Invoke(this, e);

    private static string NazwaPlikuTlumaczenia(string nazwaOryginalu) =>
        $"{Path.GetFileNameWithoutExtension(nazwaOryginalu)}_en{Path.GetExtension(nazwaOryginalu)}";
}
