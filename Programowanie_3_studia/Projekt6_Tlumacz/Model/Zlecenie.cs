namespace Programowanie_3_studia.Projekt6_Tlumacz.Model;

/// <summary>
/// Zlecenie tłumaczenia. Kompozycja: jest właścicielem tekstu oryginalnego (1)
/// i tłumaczenia (0..1 – pojawia się dopiero po udanym tłumaczeniu).
/// </summary>
public class Zlecenie
{
    public int Id { get; }
    public DateTime DataZlecenia { get; }
    public StatusZlecenia Status { get; private set; } = StatusZlecenia.Nowe;

    public Klient Klient { get; }
    public Tekst Oryginal { get; }
    public Tekst? Tlumaczenie { get; private set; }

    public Zlecenie(int id, Klient klient, Tekst oryginal)
    {
        Id = id;
        Klient = klient ?? throw new ArgumentNullException(nameof(klient));
        Oryginal = oryginal ?? throw new ArgumentNullException(nameof(oryginal));
        DataZlecenia = DateTime.Now;

        // utrzymanie spójności asocjacji dwukierunkowej Klient <-> Zlecenie
        Klient.DodajZlecenie(this);
    }

    internal void ZapiszTlumaczenie(Tekst tlumaczenie)
    {
        Tlumaczenie = tlumaczenie ?? throw new ArgumentNullException(nameof(tlumaczenie));
        Status = StatusZlecenia.Przetlumaczone;
    }

    internal void OznaczBlad()
    {
        Tlumaczenie = null;
        Status = StatusZlecenia.Blad;
    }

    public override string ToString() => $"Zlecenie #{Id} [{Status}] {Oryginal.NazwaPliku} – {Klient}";
}
