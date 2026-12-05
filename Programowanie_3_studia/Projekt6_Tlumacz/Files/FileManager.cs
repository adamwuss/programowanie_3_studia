using System.Text.Json;
using Programowanie_3_studia.Projekt6_Tlumacz.Models;

namespace Programowanie_3_studia.Projekt6_Tlumacz.Files;

public static class FileManager
{
    public static Text ReadText(string path)
    {
        return new Text(File.ReadAllText(path));
    }

    public static void WriteText(string path, Text text)
    {
        File.WriteAllText(path, text.Content);
    }

    public static WordDictionary ReadDictionary(string path)
    {
        var json = File.ReadAllText(path);
        var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
        var words = JsonSerializer.Deserialize<List<Word>>(json, options)!;

        var dictionary = new WordDictionary();
        foreach (var word in words)
        {
            dictionary.Add(word);
        }

        return dictionary;
    }
}
