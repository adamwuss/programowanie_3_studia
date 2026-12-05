namespace Programowanie_3_studia.Projekt6_Tlumacz.Models;

public class Text
{
    public string Content { get; }
    public int Length => Content.Length;

    public Text(string content)
    {
        Content = content;
    }
}
