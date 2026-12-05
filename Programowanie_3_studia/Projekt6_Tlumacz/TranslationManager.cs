using Programowanie_3_studia.Projekt6_Tlumacz.Files;
using Programowanie_3_studia.Projekt6_Tlumacz.Models;
using Programowanie_3_studia.Projekt6_Tlumacz.Services;

namespace Programowanie_3_studia.Projekt6_Tlumacz;

public class TranslationManager
{
    private readonly Translator translator;
    private readonly List<Order> orders = new();

    public TranslationManager(Translator translator)
    {
        this.translator = translator;
        translator.UnknownWord += OnUnknownWord;
    }

    public void TranslateFolder(string inputFolder, string outputFolder)
    {
        Directory.CreateDirectory(outputFolder);

        foreach (var inputPath in Directory.GetFiles(inputFolder, "*.txt"))
        {
            var fileName = Path.GetFileName(inputPath);
            Console.WriteLine($"Translating {fileName}");

            var client = new Client(Path.GetFileNameWithoutExtension(inputPath).Split('_')[0]);
            var original = FileManager.ReadText(inputPath);
            var translation = translator.Translate(original);

            FileManager.WriteText(Path.Combine(outputFolder, fileName), translation);
            orders.Add(new Order(client, original));
        }
    }

    public Dictionary<string, int> CountTextsPerClient()
    {
        return orders
            .GroupBy(order => order.Client.Name)
            .ToDictionary(group => group.Key, group => group.Count());
    }

    public Dictionary<string, double> AverageTextLengthPerClient()
    {
        return orders
            .GroupBy(order => order.Client.Name)
            .ToDictionary(group => group.Key, group => group.Average(order => order.Original.Length));
    }

    private void OnUnknownWord(object? sender, string word)
    {
        Console.WriteLine($"  Unknown word: {word}");
    }
}
