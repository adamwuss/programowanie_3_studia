using System.Text;
using Programowanie_3_studia.Projekt6_Tlumacz.Model;

namespace Programowanie_3_studia.Projekt6_Tlumacz.Pliki;

/// <summary>Odczyt tekstów do tłumaczenia z plików i zapis tłumaczeń do plików.</summary>
public static class MenedzerPlikow
{
    public static Tekst OdczytajTekst(string sciezka)
    {
        if (!File.Exists(sciezka))
            throw new FileNotFoundException("Nie znaleziono pliku z tekstem.", sciezka);

        return new Tekst(File.ReadAllText(sciezka, Encoding.UTF8), Path.GetFileName(sciezka));
    }

    public static void ZapiszTekst(string sciezka, Tekst tekst)
    {
        ArgumentNullException.ThrowIfNull(tekst);

        var katalog = Path.GetDirectoryName(sciezka);
        if (!string.IsNullOrEmpty(katalog))
            Directory.CreateDirectory(katalog);

        File.WriteAllText(sciezka, tekst.Tresc, Encoding.UTF8);
    }
}
