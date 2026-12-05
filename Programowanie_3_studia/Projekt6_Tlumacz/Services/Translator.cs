using System.Text.RegularExpressions;
using Programowanie_3_studia.Projekt6_Tlumacz.Models;

namespace Programowanie_3_studia.Projekt6_Tlumacz.Services;

public class Translator
{
    private readonly WordDictionary dictionary;

    public event EventHandler<string>? UnknownWord;

    public Translator(WordDictionary dictionary)
    {
        this.dictionary = dictionary;
    }

    public Text Translate(Text text)
    {
        return new Text(Regex.Replace(text.Content, @"\p{L}+", match => TranslateWord(match.Value)));
    }

    private string TranslateWord(string word)
    {
        var english = dictionary.Translate(word);
        if (english != null)
        {
            return english;
        }

        UnknownWord?.Invoke(this, word);
        return word;
    }
}
