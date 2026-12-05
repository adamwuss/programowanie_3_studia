namespace Programowanie_3_studia.Projekt6_Tlumacz.Models;

public class WordDictionary
{
    private readonly Dictionary<string, string> translations = new();

    public void Add(Word word)
    {
        translations[word.Polish.ToLower()] = word.English;
    }

    public string? Translate(string polishWord)
    {
        return translations.GetValueOrDefault(polishWord.ToLower());
    }
}
