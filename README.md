![](./misc/images/banner.png)

# MyEMIS - Lyceum rating tracker

[**MyEMIS** Telegram bot](https://t.me/myemis_bot) is a service, which sends you
alerts if:
- your GPA has fallen below some point
- you've received unsatisfactory mark (rating, for example 2-3)
- you've got a new mark for exams or daily ratings

## Data security and anonymity

**MyEMIS** uses [Hashicorp Vault](https://hashicorp.com/en/products/vault) to store 
your credentials (login and passwords) safely, main database stores only your marks 
and encrypted EMIS login.

**Developers do not take any real responsibility for your data safety**, but because
we also use this software by ourselves - it's in our first interest to keep data
secure. 

**In case of data breach, it's near impossible to identify you and get your 
credentials**, because database doesn't store sensitive data, and Vault is a lot 
harder to crack - as it's used in lots of businesses worldwide to secure their data

## Contribution

You are more than welcome to send pull request with new functionality, bug fixes 
and other to **develop branch**

## Contacts

**Main developer & contributor**: Alex (AKA megaplov, https://github.com/aliakseych, 
https://t.me/megaplov)
