from abc import ABC, abstractmethod
import uuid
from datetime import datetime
from dateutil.relativedelta import relativedelta
from exceptions import *
from enum import Enum 

class Periods(Enum):
  daily = 1
  fortnight = 2
  monthly = 3
  yearly = 4

class CurrencyValue(ABC):
  @abstractmethod
  def convert(self, otherCurrency: CurrencyValue) -> int:
    pass
  

class Person(ABC):
  def __init__(self):
    self.exchanges = []
    self.wallets = []
    self.notification_means = []
    self.alarms = []
    
  def add_exchange(self, exchange:Exchange):
    exchange.set_person(self)
    self.exchanges.append(exchange)
    
  def add_wallet(self, wallet:Wallet):
    wallet.set_person(self)
    self.wallets.append(wallet)
  
  def add_notification_means(self, notification_mean: NotificationMean):
    notification_mean.subscribe(self)
    
  def add_alarm(self, alarm:Alarm): 
    self.alarms.append(alarm)


class PersonBelonging(ABC):
  def __init__(self, name:str):
    self.name = name
    self.id = uuid.uuid4()
    
  def set_person(self, person:Person):
    self.person = person


class Exchange(PersonBelonging):
  def __init__(self, name: str, person: Person, wallet: Wallet, billing_date: datetime, value:CurrencyValue):
    super().__init__(name)
    if not billing_date:
      raise NoDateTimeException(f'exchange {name} does not have a date')
    self.billing_date = billing_date
    self.value = value
    self.person = person
    self.wallet = wallet
  
  def consolidate(self):
    if self.is_valid:
      self.wallet.addValue(self.value)
      self.is_valid = False


class RecurrentExchange(Exchange):
  def __init__(self, name: str, person: Person, wallet: Wallet, billing_date: datetime, value:CurrencyValue, period:Periods = Periods.monthly):
    super().__init__(name, person, wallet, billing_date, value)
    self.period = period
    
  def consolidate(self):
    super().consolidate()
    self.is_valid = True
    if self.period == Periods.daily:
      self.billing_date = self.billing_date + relativedelta(days=1)
    elif self.period == Periods.fortnight:
      current_day = self.billing_date.day
      if current_day < 15:
        self.billing_date = self.billing_date.replace(day=15)
      else:
        self.billing_date = (self.billing_date + relativedelta(months=1)).replace(day=1)
    elif self.period == Periods.monthly:
      self.billing_date = self.billing_date + relativedelta(months=1)
    elif self.period == Periods.yearly:
      self.billing_date = self.billing_date + relativedelta(years=1)


class Wallet(PersonBelonging):
  def __init__(self, name, value:CurrencyValue):
    super().__init__(name)
    self.value = value


class Alarm(PersonBelonging):
  def __init__(self, name, entity: PersonBelonging, before_days: int = 5):
    super().__init__(name)
    self.entity = entity
    self.before_days = before_days


class NotificationMean(ABC, PersonBelonging):
  def __init__(self, name):
    super().__init__(name)
    

