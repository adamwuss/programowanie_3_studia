namespace Programowanie_3_studia.Projekt6_Tlumacz.Zdarzenia;

/// <summary>Dane zdarzenia: w tekście wystąpiło słowo spoza słownika.</summary>
public class NieznaneSlowoEventArgs : EventArgs
{
    public string Slowo { get; }
    public int Pozycja { get; }
    public string NazwaPliku { get; }

    public NieznaneSlowoEventArgs(string slowo, int pozycja, string nazwaPliku)
    {
        Slowo = slowo;
        Pozycja = pozycja;
        NazwaPliku = nazwaPliku;
    }
}
