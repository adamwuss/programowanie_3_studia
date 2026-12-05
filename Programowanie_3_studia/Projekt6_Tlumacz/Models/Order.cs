namespace Programowanie_3_studia.Projekt6_Tlumacz.Models;

public class Order
{
    public Client Client { get; }
    public Text Original { get; }

    public Order(Client client, Text original)
    {
        Client = client;
        Original = original;
    }
}
