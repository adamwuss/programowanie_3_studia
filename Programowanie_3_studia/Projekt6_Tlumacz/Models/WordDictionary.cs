namespace Programowanie_3_studia.Projekt6_Tlumacz.Models;

public class WordDictionary
{
    private readonly Dictionary<string, string> translations;

    public WordDictionary(Dictionary<string, string> translations)
    {
        this.translations = translations;
    }

    public string? Translate(string polishWord)
    {
        return translations.GetValueOrDefault(polishWord.ToLower());
    }
}
