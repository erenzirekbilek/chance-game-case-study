from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import User, Transaction

@receiver(pre_save, sender=User)
def track_coin_changes(sender, instance, **kwargs):
    # Eğer bu bir güncelleme işlemiyse (yeni kayıt değilse)
    if instance.id:
        try:
            # Veritabanındaki mevcut (eski) kullanıcıyı çek
            old_user = User.objects.get(id=instance.id)
            
            # Eğer eski coin miktarı yeni coin miktarından farklıysa
            if old_user.coin != instance.coin:
                amount_diff = instance.coin - old_user.coin
                
                # Hareket kaydını (Log) oluştur
                Transaction.objects.create(
                    user=instance,
                    amount=amount_diff,
                    transaction_type='bonus', # Admin panelinden değişim genelde bonustur
                    old_balance=old_user.coin,
                    new_balance=instance.coin,
                    description=f"Sistem/Admin tarafından bakiye güncellendi."
                )
        except User.DoesNotExist:
            pass